"""Validate the attention symmetry sweep and summarize its CSV without PyTorch."""

import argparse
import ast
import csv
import hashlib
import io
import itertools
import json
import math
from pathlib import Path


DIRECTORY = Path(__file__).resolve().parent
FIELDS = (
    "seed", "dtype", "permutation", "identity", "condition", "error",
    "tolerance", "within_tolerance",
)
SEEDS = range(100)
IDENTITY = (0, 1, 2, 3)
PERMUTATIONS = tuple(itertools.permutations(IDENTITY))
TOLERANCES = {"torch.float32": 1e-4, "torch.float64": 1e-12}
CONDITIONS = ("unmasked", "fixed_mask", "permuted_mask")


def read_boolean(value):
    if value not in ("True", "False"):
        raise ValueError(f"expected True or False, got {value!r}")
    return value == "True"


def read_measurements(raw):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""), strict=True)
    if tuple(reader.fieldnames or ()) != FIELDS:
        raise ValueError(f"expected CSV columns {FIELDS}")

    missing = set(itertools.product(SEEDS, TOLERANCES, PERMUTATIONS, CONDITIONS))
    groups = {(dtype, condition): [] for dtype in TOLERANCES for condition in CONDITIONS}
    identity_errors = []
    for row in reader:
        try:
            if None in row or any(value is None for value in row.values()):
                raise ValueError("row has the wrong number of fields")
            permutation = ast.literal_eval(row["permutation"])
            if not isinstance(permutation, tuple) or any(type(i) is not int for i in permutation):
                raise ValueError("permutation must be a tuple of integers")
            dtype, condition = row["dtype"], row["condition"]
            configuration = (int(row["seed"]), dtype, permutation, condition)
            if configuration not in missing:
                raise ValueError(f"unexpected or duplicate configuration {configuration}")
            missing.remove(configuration)

            identity = read_boolean(row["identity"])
            if identity != (permutation == IDENTITY):
                raise ValueError("identity flag disagrees with the permutation")
            error, tolerance = float(row["error"]), float(row["tolerance"])
            if not math.isfinite(error) or error < 0:
                raise ValueError("error must be finite and nonnegative")
            if tolerance != TOLERANCES[dtype]:
                raise ValueError(f"unexpected tolerance for {dtype}")
            if read_boolean(row["within_tolerance"]) != (error <= tolerance):
                raise ValueError("within_tolerance flag disagrees with the error")

            if identity:
                identity_errors.append(error)
            else:
                groups[dtype, condition].append(error)
        except (ValueError, SyntaxError) as exc:
            raise ValueError(f"CSV line {reader.line_num}: {exc}") from exc

    if missing:
        raise ValueError(f"{len(missing)} missing configurations, including {min(missing)}")
    return groups, identity_errors


def quantile(sorted_values, probability):
    index = (len(sorted_values) - 1) * probability
    lower = math.floor(index)
    upper = math.ceil(index)
    return sorted_values[lower] + (index - lower) * (sorted_values[upper] - sorted_values[lower])


def summarize_group(errors, dtype, condition):
    errors.sort()
    tolerance = TOLERANCES[dtype]
    within = sum(error <= tolerance for error in errors)
    return {
        "dtype": dtype,
        "condition": condition,
        "samples": len(errors),
        "tolerance": tolerance,
        "minimum": errors[0],
        "median": quantile(errors, 0.5),
        "p95": quantile(errors, 0.95),
        "maximum": errors[-1],
        "within_tolerance": within,
        "within_tolerance_percent": 100 * within / len(errors),
    }


def summarize(source):
    raw = source.read_bytes()
    groups, identity_errors = read_measurements(raw)
    included = sum(len(errors) for errors in groups.values())
    return {
        "schema_version": 1,
        "source": {"file": source.name, "sha256": hashlib.sha256(raw).hexdigest()},
        "design": {
            "seeds": {"first": SEEDS.start, "last": SEEDS.stop - 1, "count": len(SEEDS)},
            "sequence_length": len(IDENTITY),
            "permutations_per_seed_and_dtype": len(PERMUTATIONS),
            "dtypes": list(TOLERANCES),
            "conditions": list(CONDITIONS),
        },
        "counts": {
            "measurements": included + len(identity_errors),
            "unique_configurations": included + len(identity_errors),
            "non_identity_measurements": included,
            "identity_measurements": len(identity_errors),
        },
        "metric": "maximum absolute elementwise difference",
        "quantile_interpolation": "linear",
        "identity_control": {
            "permutation": IDENTITY,
            "zero_error_rows": sum(error == 0 for error in identity_errors),
            "maximum_error": max(identity_errors),
        },
        "non_identity_statistics": [
            summarize_group(errors, dtype, condition)
            for (dtype, condition), errors in groups.items()
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DIRECTORY / "results/04_attention_symmetry_sweep.csv")
    parser.add_argument("--output", type=Path, default=DIRECTORY / "04_attention_symmetry_summary.json")
    args = parser.parse_args()
    if args.csv.resolve() == args.output.resolve() or (
        args.output.exists() and args.csv.exists() and args.output.samefile(args.csv)
    ):
        parser.error("the JSON output must be separate from the raw CSV")
    try:
        summary = summarize(args.csv)
        args.output.write_text(
            json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n",
        )
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f"Validation failed: {exc}\n")
    print(f"Validated {summary['counts']['measurements']:,} measurements. Wrote {args.output}")


if __name__ == "__main__":
    main()
