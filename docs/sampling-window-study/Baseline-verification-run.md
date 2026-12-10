# Baseline reproduction verification

- Date: 2026-12-10
- Scope: Mentor-requested baseline check. Independent student replication remains separate.
- Code state: azh992/PhysAI main @ 215e7d4, no local changes
- Machine: cloud Linux workspace (recorded from metadata.json after the run)

## Pre-run predictions

1. `uv sync --locked` installs the pinned environment without changing `uv.lock`.
2. All 22 tests pass (the count REVIEW.md reports).
3. The quick protocol writes a fresh `results/quick-verify/` and leaves `results/full/` untouched.
4. The full protocol's SHA-256, computed from the code, equals the archived
   `159705147e3bafb8c830ad39c0566c79f103eb2a595f60c6986a459b8ac49d27`.
   The quick protocol has a different hash, because its settings differ.
5. Seeded scientific values (FD errors, alpha estimates) are deterministic on this machine;
   runtimes differ from the Apple M5 Max archive. Cross-platform floats may differ slightly.

A protocol hash mismatch or a failing test would have prompted further investigation.

## Results

- Machine: Intel Xeon @ 2.30 GHz, 2 logical CPUs, Python 3.12.3, torch 2.15.0 (archive: Apple M5 Max, Python 3.12.16).
- `uv sync --locked`: installed; `uv.lock` unchanged (git status clean).
- `uv run --locked pytest -q`: 22 passed, 1 warning, 12.2 s.
- Quick protocol, 2 workers, into `results/quick-verify/`: 48.1 s, 10 forward + 16 inverse rows.
- Hashes: full protocol from code = 1597051…9d27, identical to the archived `results/full/metadata.json`.
  Quick protocol = 0ad254b7…f7ec (different settings, as expected; matches its own metadata).
- Determinism: a second quick run (`results/quick-verify-2/`) matched every non-runtime cell exactly (0 differences in 26 rows).
- `results/full/` untouched.

The quick verification results matched all five predictions.

## Full protocol results

- Command: `uv run --locked physai run --out results/full-verify --workers 2`. Took 584.7 s on this 2-CPU machine (archive: 198.9 s on 8 workers).
- Protocol hash 1597051…9d27: identical to the archive.
- Rows: 31 forward + 70 inverse, the same set of runs as `results/full/`.
- FD values agree with the archive to floating-point precision (largest relative difference 6e-10).
- PINN estimates differed across the two environments. The largest relative change in `alpha_hat` was approximately 0.05%
  (largest case: seed 1, 32 readings, SD 0.01, 0.50207 -> 0.50232).
- Headline condition (32 readings, SD 0.01), new vs archived medians:
  FD alpha error 0.515% vs 0.515%; PINN 0.332% vs 0.331%; FD field error 0.226% vs 0.226%; PINN 0.328% vs 0.327%.
- The full run reproduced the reported comparisons: FD has the lower median field error in 7 of 7 conditions, and the PINN's
  paired alpha wins are identical in every condition (3, 1, 0, 2, 2, 2, 1). Forward PINN at 4,000 steps: 0.075%, as archived.

The full run reproduced the archive’s reported numerical comparisons and rankings on a second machine. Sasha’s independent Step 2 run and journal entry remain pending.
