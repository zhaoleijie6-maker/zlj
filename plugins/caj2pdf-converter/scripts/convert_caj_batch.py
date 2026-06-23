#!/usr/bin/env python3
import argparse
import csv
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
CAJ2PDF_DIR = PLUGIN_ROOT / "scripts" / "caj2pdf"
CAJ2PDF = CAJ2PDF_DIR / "caj2pdf"
VENDOR_DIR = PLUGIN_ROOT / "_vendor" / "python"


def run(args, cwd=None, env=None):
    return subprocess.run(
        args,
        cwd=cwd,
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )


def ensure_dependencies(python):
    marker = VENDOR_DIR / "PyPDF2"
    if marker.exists():
        return
    VENDOR_DIR.mkdir(parents=True, exist_ok=True)
    req = CAJ2PDF_DIR / "requirements.txt"
    result = run([python, "-m", "pip", "install", "-r", str(req), "--target", str(VENDOR_DIR)])
    if result.returncode != 0:
        raise SystemExit(result.stdout)


def detect_type(python, caj_file, env):
    result = run([python, str(CAJ2PDF), "show", str(caj_file)], env=env)
    file_type = ""
    for line in result.stdout.splitlines():
        if "Type:" in line:
            file_type = line.split("Type:", 1)[1].strip()
            break
    return file_type, result


def convert_one(python, caj_file, output_file, overwrite, env):
    if output_file.exists() and not overwrite:
        return {
            "file": caj_file.name,
            "type": "",
            "status": "Skipped",
            "message": "PDF already exists",
        }

    file_type, show_result = detect_type(python, caj_file, env)
    if show_result.returncode != 0:
        return {
            "file": caj_file.name,
            "type": file_type,
            "status": "Failed",
            "message": show_result.stdout.strip(),
        }

    result = run(
        [python, str(CAJ2PDF), "convert", str(caj_file), "-o", str(output_file)],
        cwd=caj_file.parent,
        env=env,
    )
    for tmp_name in ("pdf.tmp", "pdf_toc.pdf"):
        tmp = caj_file.parent / tmp_name
        if tmp.exists():
            tmp.unlink()

    if result.returncode == 0 and output_file.exists():
        return {
            "file": caj_file.name,
            "type": file_type,
            "status": "Converted",
            "message": output_file.name,
        }
    return {
        "file": caj_file.name,
        "type": file_type,
        "status": "Failed",
        "message": result.stdout.strip(),
    }


def main():
    parser = argparse.ArgumentParser(description="Batch convert .caj files to PDF with bundled caj2pdf.")
    parser.add_argument("source", nargs="?", default=".", help="File or directory containing .caj files.")
    parser.add_argument("-o", "--output-dir", help="Directory for PDFs. Defaults to each source file directory.")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing PDFs.")
    parser.add_argument("--no-install", action="store_true", help="Do not install Python dependencies automatically.")
    args = parser.parse_args()

    python = sys.executable
    if not args.no_install:
        ensure_dependencies(python)

    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join([str(VENDOR_DIR), str(CAJ2PDF_DIR), env.get("PYTHONPATH", "")])

    source = Path(args.source).resolve()
    if source.is_file():
        caj_files = [source]
        root = source.parent
    else:
        root = source
        caj_files = sorted(root.glob("*.caj"))

    output_dir = Path(args.output_dir).resolve() if args.output_dir else None
    if output_dir:
        output_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    for caj_file in caj_files:
        pdf_dir = output_dir or caj_file.parent
        output_file = pdf_dir / f"{caj_file.stem}.pdf"
        rows.append(convert_one(python, caj_file, output_file, args.overwrite, env))

    log_path = (output_dir or root) / "caj2pdf_batch_log.csv"
    try:
        with log_path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["file", "type", "status", "message"])
            writer.writeheader()
            writer.writerows(rows)
    except PermissionError:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_path = (output_dir or root) / f"caj2pdf_batch_log_{stamp}.csv"
        with log_path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["file", "type", "status", "message"])
            writer.writeheader()
            writer.writerows(rows)

    for row in rows:
        print(f"{row['status']}: {row['file']} -> {row['message']}")
    print(f"Log written to {log_path}")

    failures = [row for row in rows if row["status"] == "Failed"]
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
