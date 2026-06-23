---
name: caj2pdf-converter
description: Convert CNKI .caj files to PDF using bundled caj2pdf. Use when the user asks to batch convert CAJ/KDH-style .caj files, inspect CAJ file types, convert Chinese CNKI literature files to PDFs, or reuse caj2pdf across projects.
---

# CAJ2PDF Converter

Use the bundled script instead of rewriting conversion logic.

## Workflow

1. Inspect the target folder before converting. Count `.caj` files and existing `.pdf` files.
2. Tell the user which files will be modified or created before running conversion.
3. Run:

```powershell
python C:\Users\10900\plugins\caj2pdf-converter\scripts\convert_caj_batch.py <folder-or-file>
```

Use `--overwrite` only when the user asks to replace existing PDFs.

For a custom output directory:

```powershell
python C:\Users\10900\plugins\caj2pdf-converter\scripts\convert_caj_batch.py <folder-or-file> --output-dir <pdf-folder>
```

## Notes

- The script vendors and uses `scripts/caj2pdf`.
- Python dependencies are installed into the plugin-local `_vendor/python` directory on first use.
- KDH-style `.caj` files are attempted by caj2pdf's `_convert_kdh` path.
- If `mutool` is not available, the bundled caj2pdf fallback keeps extracted PDF data directly.
- A `caj2pdf_batch_log.csv` file is written next to the outputs.

## Reporting

After conversion, report the number of `.caj` inputs, generated or skipped PDFs, failures, and the log path.
