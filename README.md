# zlj Codex plugins

This repository stores reusable Codex plugins and skills.

## caj2pdf-converter

Location: `plugins/caj2pdf-converter`

Purpose: batch convert CNKI `.caj` files, including supported KDH-style `.caj` files, to PDF with bundled `caj2pdf`.

Typical prompt in Codex:

```text
Use caj2pdf-converter to convert the .caj files in this folder to PDF.
```

The plugin writes a `caj2pdf_batch_log.csv` file next to the outputs.
