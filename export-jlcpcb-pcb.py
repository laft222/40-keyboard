"""Export JLCPCB-ready Gerber + Excellon drill ZIP from hybrid-route-review.kicad_pcb.

Uses local `kicad-cli` (KiCad 9) if available, otherwise falls back to the
official `kicad/kicad:9.0` Docker image. Runs KiCad 9 DRC first and fails if
any error, warning, or unconnected item is found.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PCB_FILE = "hybrid-route-review.kicad_pcb"
OUT_DIR = ROOT / "outputs/keyboard40"
ZIP_PATH = OUT_DIR / "Keyboard40_RevE_PCB_JLCPCB_Gerbers.zip"
PREFIX = "Keyboard40_RevE_PCB"

# Protel extensions + standard JLCPCB naming
RENAME_MAP = {
    "hybrid-route-review-F_Cu.gtl": f"{PREFIX}-F_Cu.gtl",
    "hybrid-route-review-B_Cu.gbl": f"{PREFIX}-B_Cu.gbl",
    "hybrid-route-review-F_Mask.gts": f"{PREFIX}-F_Mask.gts",
    "hybrid-route-review-B_Mask.gbs": f"{PREFIX}-B_Mask.gbs",
    "hybrid-route-review-f_silkscreen.gto": f"{PREFIX}-F_Silkscreen.gto",
    "hybrid-route-review-b_silkscreen.gbo": f"{PREFIX}-B_Silkscreen.gbo",
    "hybrid-route-review-Edge_Cuts.gm1": f"{PREFIX}-Edge_Cuts.gm1",
    "hybrid-route-review-PTH.drl": f"{PREFIX}-PTH.drl",
    "hybrid-route-review-NPTH.drl": f"{PREFIX}-NPTH.drl",
}


def run_kicad(out_dir: Path) -> None:
    inner_cmd = (
        f'kicad-cli pcb drc --severity-all --format json --output /out/drc.json {PCB_FILE} && '
        f'kicad-cli pcb export gerbers --output /out/ '
        f'--layers "F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" '
        f'--subtract-soldermask --no-x2 --precision 6 {PCB_FILE} && '
        f'kicad-cli pcb export drill --output /out/ --format excellon '
        f'--drill-origin absolute --excellon-units mm '
        f'--excellon-zeros-format decimal --excellon-oval-format route '
        f'--excellon-separate-th {PCB_FILE}'
    )
    if shutil.which("kicad-cli"):
        cmd = inner_cmd.replace("/out", str(out_dir))
        subprocess.run(["bash", "-c", cmd], cwd=ROOT, check=True)
    else:
        subprocess.run(
            [
                "docker", "run", "--rm",
                "--user", f"{os.getuid()}:{os.getgid()}",
                "-e", "HOME=/tmp",
                "-v", f"{ROOT}:/work",
                "-v", f"{out_dir}:/out",
                "-w", "/work",
                "kicad/kicad:9.0",
                "bash", "-c", inner_cmd,
            ],
            check=True,
        )


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="jlcpcb_pcb_") as tmp:
        tmp_path = Path(tmp)
        run_kicad(tmp_path)

        drc = json.loads((tmp_path / "drc.json").read_text(encoding="utf-8"))
        violations = drc.get("violations", [])
        unconnected = drc.get("unconnected_items", [])
        if violations or unconnected:
            print(f"DRC FAILED: {len(violations)} violations, {len(unconnected)} unconnected", file=sys.stderr)
            return 1
        print("[PASS] KiCad 9 DRC: 0 violations, 0 unconnected items")

        missing = [src for src in RENAME_MAP if not (tmp_path / src).is_file()]
        if missing:
            print(f"Missing expected Gerber/Drill files: {missing}", file=sys.stderr)
            return 1

        with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for src_name, dst_name in RENAME_MAP.items():
                src_file = tmp_path / src_name
                if src_file.stat().st_size == 0:
                    print(f"Empty manufacturing file: {src_name}", file=sys.stderr)
                    return 1
                zf.write(src_file, arcname=dst_name)
                print(f"  + {dst_name} ({src_file.stat().st_size:,} bytes)")

    print(f"[PASS] Wrote JLCPCB upload package: {ZIP_PATH} ({ZIP_PATH.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
