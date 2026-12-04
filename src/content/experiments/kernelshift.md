---
title: KernelShift
description: A closer look at the memory access patterns behind GPU kernel optimization.
kind: GPU kernels
status: In progress
order: 4
---

## Working question

How does the layout of a tensor affect the work of reading it? Two kernels can evaluate the same expression while asking memory for quite different patterns of addresses.

## First comparison

Start with a small matrix operation and write down which addresses adjacent threads request. Compare contiguous and strided layouts with identical shapes and data types. Check numerical agreement before interpreting timings.
