import argparse
from pathlib import Path

from .experiments import PROTOCOLS, run
from .report import make_report
from .windows import WINDOW_PROTOCOLS, run_windows


def positive_int(text):
    try:
        value = int(text)
    except ValueError:
        value = 0
    if value < 1:
        raise argparse.ArgumentTypeError(f"must be a positive integer, got {text!r}")
    return value


def main(argv=None):
    ap = argparse.ArgumentParser(prog="physai", description="FTCS vs PINN heat-equation study")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run a protocol, export CSV/metadata, charts and report")
    r.add_argument("--quick", action="store_true", help="small smoke protocol (default: full)")
    r.add_argument("--out", type=Path, help="output folder (default: results/<protocol>)")
    r.add_argument("--workers", type=positive_int, help="parallel processes (default: min(8, cpus))")
    rep = sub.add_parser("report", help="rebuild charts and report from an output folder")
    rep.add_argument("out", type=Path)
    win = sub.add_parser("windows", help="early vs late sampling-window study (pilot or evaluation)")
    win.add_argument("stage", choices=sorted(WINDOW_PROTOCOLS))
    win.add_argument("--out", type=Path, help="output folder (default: results/window-<stage>)")
    win.add_argument("--workers", type=positive_int, help="parallel processes (default: min(8, cpus))")
    args = ap.parse_args(argv)
    if args.cmd == "windows":
        wp = WINDOW_PROTOCOLS[args.stage]
        meta = run_windows(wp, args.out or Path("results") / f"window-{wp.name}", args.workers)
        print(f"{wp.name}: {meta['n_rows']} fits, {meta['wall_time_s']:.1f} s, "
              f"protocol {meta['protocol_sha256'][:12]}, code {meta['code_sha'][:12]}")
        return
    if args.cmd == "run":
        proto = PROTOCOLS["quick" if args.quick else "full"]
        out = args.out or Path("results") / proto.name
        meta = run(proto, out, args.workers)
        print(f"{proto.name}: {meta['wall_time_s']:.1f} s, protocol {meta['protocol_sha256'][:12]}")
    else:
        out = args.out
    print(f"report: {make_report(out)}")
