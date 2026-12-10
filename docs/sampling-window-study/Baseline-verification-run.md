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

The quick verification results matched all five predictions. Comparing newly generated values against `results/full/` requires a full protocol run and remains pending.
