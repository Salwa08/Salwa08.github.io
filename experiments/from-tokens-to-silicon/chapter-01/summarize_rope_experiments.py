"""Validate the three archived RoPE CSVs and regenerate their JSON summaries."""

import argparse
import csv
import hashlib
import io
import itertools
import json
import math
from collections import defaultdict
from pathlib import Path

from summarize_attention_symmetry import quantile


CHAPTER = Path(__file__).resolve().parent
STRATEGIES = (
    "native_fp32", "position_rounding", "frequency_rounding",
    "phase_rounding", "trig_fp32", "mixed_reference",
)
OFFSETS_07 = (0, 100, 1000, 8192, 32768, 131072, 10**6, 10**7, 2**24, 10**8, 10**9)
OFFSETS_09 = (0, 8192, 32768, 131072, 10**6, 10**7, 10**8, 10**9)
TOLERANCES = {"torch.float32": 1e-5, "torch.float64": 1e-12}


def read_csv(path, dimensions, metrics, flags=()):
    raw = path.read_bytes()
    columns = [*dimensions, *metrics, *flags]
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""), strict=True)
    if reader.fieldnames != columns:
        raise ValueError(f"{path.name}: expected columns {columns}")

    missing = set(itertools.product(*dimensions.values()))
    rows = []
    for record in reader:
        try:
            if None in record or any(value is None for value in record.values()):
                raise ValueError("wrong number of columns")
            row = {
                key: int(record[key]) if isinstance(values[0], int) else record[key]
                for key, values in dimensions.items()
            }
            configuration = tuple(row.values())
            if configuration not in missing:
                raise ValueError(f"unexpected or duplicate configuration {configuration}")
            missing.remove(configuration)
            for key, convert in metrics.items():
                value = convert(record[key])
                if not math.isfinite(value) or (key.endswith("_error") and value < 0):
                    raise ValueError(f"invalid value for {key}: {value}")
                row[key] = value
            for key in flags:
                if record[key] not in ("True", "False"):
                    raise ValueError(f"expected True or False for {key}")
                row[key] = record[key] == "True"
            rows.append(row)
        except ValueError as exc:
            raise ValueError(f"{path.name} line {reader.line_num}: {exc}") from exc
    if missing:
        raise ValueError(f"{path.name}: {len(missing)} missing configurations, including {min(missing)}")

    rows.sort(key=lambda row: tuple(row[key] for key in dimensions))
    return rows, {
        "schema_version": 1,
        "source": {"file": path.name, "sha256": hashlib.sha256(raw).hexdigest()},
        "configurations": {key: list(values) for key, values in dimensions.items()},
        "measurements": len(rows),
        "unique_configurations": len(rows),
    }


def grouped_statistics(rows, keys, metrics):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[key] for key in keys)].append(row)
    statistics = []
    for configuration, group in sorted(groups.items()):
        item = dict(zip(keys, configuration))
        item["samples"] = len(group)
        for metric in metrics:
            values = sorted(row[metric] for row in group)
            item[metric] = {
                "median": quantile(values, 0.5),
                "p95": quantile(values, 0.95),
                "maximum": values[-1],
            }
        statistics.append(item)
    return statistics


def summarize_error_sources(path):
    errors = ("shift_error", "reference_error")
    rows, report = read_csv(
        path, {"strategy": STRATEGIES, "offset": OFFSETS_07},
        {"query_position": int, "key_position": int, "score": float, **dict.fromkeys(errors, float)},
    )
    baseline = {row["strategy"]: row["score"] for row in rows if row["offset"] == 0}
    for row in rows:
        offset = row["offset"]
        if row["query_position"] != offset + 12 or row["key_position"] != offset + 5:
            raise ValueError(f"{path.name}: position disagrees with offset for {row}")
        if row["shift_error"] != abs(row["score"] - baseline[row["strategy"]]):
            raise ValueError(f"{path.name}: shift_error disagrees with baseline for {row}")
    return {
        **report, "quantile_interpolation": "linear",
        "by_strategy": grouped_statistics(rows, ("strategy",), errors),
        "by_strategy_and_offset": rows,
    }


def summarize_cache(path):
    errors = ("key_error", "score_error", "output_error")
    rows, report = read_csv(
        path, {"dtype": tuple(TOLERANCES), "step": range(1, 1025)},
        {**dict.fromkeys(errors, float), "rotations_recomputed": int,
         "rotations_cached": int, "tolerance": float}, flags=("passed",),
    )
    passed_counts = dict.fromkeys(TOLERANCES, 0)
    for row in rows:
        step, dtype = row["step"], row["dtype"]
        tolerance = TOLERANCES[dtype]
        if row["rotations_recomputed"] != step * (step + 1) // 2 or row["rotations_cached"] != step:
            raise ValueError(f"{path.name}: rotation counts disagree at {dtype} step {step}")
        if row["tolerance"] != tolerance or row["passed"] != all(row[key] <= tolerance for key in errors):
            raise ValueError(f"{path.name}: tolerance or pass flag disagrees at {dtype} step {step}")
        passed_counts[dtype] += row["passed"]

    final = {row["dtype"]: row for row in rows if row["step"] == 1024}
    by_dtype = grouped_statistics(rows, ("dtype",), errors)
    for item in by_dtype:
        dtype = item["dtype"]
        recomputed, cached = (final[dtype][key] for key in ("rotations_recomputed", "rotations_cached"))
        item.update(
            passes=passed_counts[dtype], tolerance=TOLERANCES[dtype],
            rotations_recomputed=recomputed, rotations_cached=cached, rotation_reduction=recomputed / cached,
        )
    return {**report, "quantile_interpolation": "linear", "by_dtype": by_dtype}


def summarize_sweep(path):
    errors = ("shift_error", "reference_error", "normalized_error")
    rows, report = read_csv(
        path,
        {"seed": range(100), "head_dim": (32, 64, 128), "relative_displacement": (-1, -7, -128, -1024),
         "offset": OFFSETS_09, "strategy": STRATEGIES},
        dict.fromkeys(("score", "reference", *errors), float),
    )
    def pair(row):
        return row["seed"], row["head_dim"], row["relative_displacement"]

    baseline = {
        (*pair(row), row["strategy"]): row["score"] for row in rows if row["offset"] == 0
    }
    references, norm_products = {}, {}
    for row in rows:
        key = pair(row)
        score, reference = row["score"], row["reference"]
        absolute_error, normalized_error = row["reference_error"], row["normalized_error"]
        if reference != references.setdefault(key, reference):
            raise ValueError(f"{path.name}: FP64 reference changes within {key}")
        if absolute_error != abs(score - reference):
            raise ValueError(f"{path.name}: reference_error disagrees with score for {row}")
        if row["shift_error"] != abs(score - baseline[(*key, row["strategy"])]):
            raise ValueError(f"{path.name}: shift_error disagrees with baseline for {row}")
        if (absolute_error == 0) != (normalized_error == 0):
            raise ValueError(f"{path.name}: normalized error disagrees with zero reference error for {row}")
        if normalized_error:
            norm_product = absolute_error / normalized_error
            expected = norm_products.setdefault(key[:2], norm_product)
            if not math.isfinite(norm_product) or not math.isclose(norm_product, expected, rel_tol=1e-12):
                raise ValueError(f"{path.name}: inconsistent normalization for seed and dimension {key[:2]}")

    base = ("strategy", "offset")
    return {
        **report, "quantile_interpolation": "linear",
        "metric_definitions": {
            "shift_error": "absolute difference from the same strategy at offset zero",
            "reference_error": "absolute difference from the FP64 relative-displacement score",
            "normalized_error": "reference_error divided by the product of the FP64 vector norms",
        },
        "by_strategy_and_offset": grouped_statistics(rows, base, errors),
        "by_strategy_offset_and_displacement": grouped_statistics(rows, (*base, "relative_displacement"), errors),
        "by_strategy_offset_and_head_dimension": grouped_statistics(rows, (*base, "head_dim"), errors),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results-dir", type=Path, default=CHAPTER / "results")
    parser.add_argument("--output-dir", type=Path, default=CHAPTER)
    args = parser.parse_args()
    investigations = {
        "07_rope_error_sources": summarize_error_sources,
        "08_rope_cache_equivalence": summarize_cache,
        "09_rope_stability_sweep": summarize_sweep,
    }
    try:
        sources = {name: args.results_dir / f"{name}.csv" for name in investigations}
        outputs = {name: args.output_dir / f"{name}_summary.json" for name in investigations}
        for path in outputs.values():
            if path.exists() and any(path.samefile(source) for source in sources.values()):
                raise ValueError(f"summary output points to a raw CSV: {path}")
        reports = {name: summarize(sources[name]) for name, summarize in investigations.items()}
        for name, report in reports.items():
            outputs[name].write_text(json.dumps(report, indent=2, allow_nan=False) + "\n",
                                    encoding="utf-8", newline="\n")
            print(f"Validated {report['measurements']:,} rows. Wrote {outputs[name].name}")
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f"Validation failed: {exc}\n")


if __name__ == "__main__":
    main()
