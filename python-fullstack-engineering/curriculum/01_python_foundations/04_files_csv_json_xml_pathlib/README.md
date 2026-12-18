# Module 01.04 — Files, CSV, JSON, XML & Pathlib

> **Navigation:** [← Module 03](../03_exceptions_and_defensive_code/README.md) · [Level 01 Home](../README.md) · [Next: Datetime, Decimal, Regex & Algorithms →](../05_datetime_decimal_regex_algorithms/README.md)

## Mental Model

Data engineering pipelines constantly ingest and emit files: CSV settlement extracts, JSON/NDJSON event streams, and XML ISO 20022 payment messages. Always use `pathlib.Path` for cross-platform paths, explicit `encoding="utf-8"`, `tempfile.TemporaryDirectory` for hermetic tests, and streaming line-by-line iteration so large files never blow up RAM.

```mermaid
flowchart TB
    A["Input Files (CSV / JSON<br/>/ XML)"] -->|"pathlib + UTF-8"| B["Streaming Parser"]
    B -->|"Decimal & Schema<br/>Check"| C["Normalized Records"]
    C -->|"Atomic Write (temp +<br/>replace)"| D["Output NDJSON Ledger"]
```

## Progressive Concepts

1. **`pathlib.Path` Operations**: Joining paths with `/`, inspecting `.stem`/`.suffix`, and creating directories safely with `mkdir(parents=True, exist_ok=True)`.
2. **CSV Settlement Parsing & Writing**: Reading `csv.DictReader` rows into exact `Decimal` amounts and computing control totals.
3. **JSON & NDJSON (JSON Lines)**: Serializing `Decimal` safely as strings (never lossy floats) and streaming newline-delimited JSON.
4. **XML ISO 20022-Style Parsing**: Extracting structured payment tags with `xml.etree.ElementTree`.
5. **Streaming Large Files**: Processing files lazily one line at a time in `O(1)` memory.
6. **Atomic File Writes**: Writing to a staging file and calling `Path.replace()` so downstream readers never observe partial files.

## Run Locally

```bash
uv run python curriculum/01_python_foundations/04_files_csv_json_xml_pathlib/files_csv_json_xml_pathlib.py
```
