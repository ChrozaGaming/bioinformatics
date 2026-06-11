"""Command-line interface for BioMol3D."""

import argparse
import sys
import time

from .dna import DNAHelix, random_sequence
from .molecules import get_molecule, MOLECULES
from .styling import THEMES
from .render import render_animation, render_still


def _progress(done, total):
    bar = int(28 * done / total)
    pct = 100 * done / total
    sys.stdout.write(f"\r  rendering [{'#' * bar}{'.' * (28 - bar)}] "
                     f"{pct:5.1f}%  ({done}/{total})")
    sys.stdout.flush()
    if done == total:
        sys.stdout.write("\n")


def build_parser():
    p = argparse.ArgumentParser(
        prog="biomol3d",
        description="Generate beautiful 3D animations of biomolecules (DNA, "
                    "small molecules).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "examples:\n"
            "  python -m biomol3d.cli paracetamol              # pink pharmaceutical view\n"
            "  python -m biomol3d.cli dna --sequence ATGCGCTAGCTAGCGGATCC\n"
            "  python -m biomol3d.cli dna --length 40 --theme synthwave --mode build\n"
            "  python -m biomol3d.cli molecule --name caffeine --theme neon\n"
            "  python -m biomol3d.cli dna --length 24 --still -o helix.png\n"
        ),
    )
    sub = p.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--theme", default="neon", choices=sorted(THEMES),
                        help="visual theme (default: neon)")
    common.add_argument("-o", "--output", default=None,
                        help="output file path (.gif / .mp4 / .png)")
    common.add_argument("--format", dest="fmt", default=None,
                        choices=["gif", "mp4"], help="animation format")
    common.add_argument("--frames", type=int, default=120,
                        help="number of animation frames (default: 120)")
    common.add_argument("--fps", type=int, default=30,
                        help="frames per second (default: 30)")
    common.add_argument("--mode", default="spin", choices=["spin", "build"],
                        help="spin in place or build up while spinning")
    common.add_argument("--elev", type=float, default=12.0,
                        help="camera elevation in degrees (default: 12)")
    common.add_argument("--still", action="store_true",
                        help="render a single PNG image instead of animation")
    common.add_argument("--interactive", "-i", action="store_true",
                        help="open a draggable 3D window (rotate with the mouse)")
    common.add_argument("--html", nargs="?", const="__auto__", default=None,
                        metavar="FILE",
                        help="export a draggable browser viewer (HTML, needs plotly); "
                             "optionally give a path")
    common.add_argument("--azim", type=float, default=45.0,
                        help="camera azimuth for stills/window (default: 45)")

    d = sub.add_parser("dna", parents=[common], help="render a DNA/RNA helix")
    g = d.add_mutually_exclusive_group()
    g.add_argument("--sequence", help="explicit nucleotide sequence (A/T/G/C/U)")
    g.add_argument("--length", type=int, help="generate a random sequence")
    d.add_argument("--rna", action="store_true", help="treat as RNA (A pairs U)")
    d.add_argument("--seed", type=int, default=None,
                   help="random seed for --length")

    m = sub.add_parser("molecule", parents=[common],
                       help="render a small molecule (ball-and-stick)")
    m.add_argument("--name", required=True, choices=MOLECULES,
                   help="molecule to render")

    sub.add_parser("list", help="list available molecules and themes")
    sub.add_parser("paracetamol", help="interactive paracetamol viewer (pink theme)")
    return p


def _default_output(args, label):
    if args.output:
        return args.output
    if args.still:
        return f"{label}.png"
    ext = args.fmt or "gif"
    return f"{label}.{ext}"


def main(argv=None):
    args = build_parser().parse_args(argv)

    if args.command == "list":
        print("Molecules:", ", ".join(MOLECULES))
        print("Themes:   ", ", ".join(sorted(THEMES)))
        return 0

    if args.command == "paracetamol":
        from .viewer import export_html_paracetamol
        print("Generating beautiful paracetamol viewer (pink theme)…")
        out = export_html_paracetamol("paracetamol.html", auto_open=True)
        print(f"✓ opened {out}")
        return 0

    obj, label, title, subtitle = _build_object(args)
    print(f"› {subtitle}")
    return _emit(obj, label, title, subtitle, args)


def _build_object(args):
    """Construct the molecule/helix and its display labels from CLI args."""
    if args.command == "dna":
        seq = args.sequence or random_sequence(args.length or 24, seed=args.seed)
        obj = DNAHelix(seq, rna=args.rna)
        label = "rna_helix" if args.rna else "dna_helix"
        title = "RNA Helix" if args.rna else "DNA Double Helix"
    else:  # molecule
        obj = get_molecule(args.name)
        label = args.name.lower()
        title = obj.name
    return obj, label, title, obj.describe()


def _emit(obj, label, title, subtitle, args):
    """Dispatch to the requested output: window, HTML, still, or animation."""
    if args.interactive:
        from .viewer import show_interactive
        print(f"› opening interactive window (theme={args.theme})…")
        show_interactive(obj, theme=args.theme, title=title,
                         subtitle=subtitle, elev=args.elev, azim=args.azim)
        return 0

    if args.html is not None:
        from .viewer import export_html
        out = (args.output if args.html == "__auto__" else args.html) \
            or f"{label}.html"
        if not out.endswith(".html"):
            out += ".html"
        print(f"› theme={args.theme}  ->  {out}")
        try:
            export_html(obj, out, theme=args.theme, title=title,
                        subtitle=subtitle, auto_open=True)
        except RuntimeError as exc:
            print(f"✗ {exc}")
            return 1
        print(f"✓ wrote draggable viewer  ->  {out}  (opens in your browser)")
        return 0

    output = _default_output(args, label)
    print(f"› theme={args.theme}  ->  {output}")
    t0 = time.time()
    if args.still:
        render_still(obj, output, theme=args.theme, title=title,
                     subtitle=subtitle, elev=args.elev, azim=args.azim)
    else:
        render_animation(obj, output, theme=args.theme, frames=args.frames,
                         fps=args.fps, title=title, subtitle=subtitle,
                         mode=args.mode, elev=args.elev, fmt=args.fmt,
                         on_progress=_progress)
    print(f"✓ done in {time.time() - t0:.1f}s  ->  {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
