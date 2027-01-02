# Changelog

## [2.0.0] — Unreleased candidate

### Changed
- Clarify the six registered formats and incremental read/write capabilities. The previous Protobuf and unrestricted streaming descriptions did not reflect the implemented converters.
- Python API: `convert_batch()` now returns a `BatchConversionResult` rather than a list.
  Use `batch.results` for conversion outcomes and `batch.skipped` for matched files
  skipped due to format mismatch or unknown format. Previous list-based callers must
  migrate iteration, indexing, length and empty-result checks to `batch.results`.
  The CLI reports skipped files separately.

### Fixed
- Preserve meaningful whitespace in nonempty CSV cells; genuinely empty cells still become null.
- Fix ruff F402 lint error by renaming shadowed loop variable (`field` → `s_field`)
  in `AvroWriter` schema iteration.

### Release-channel notes
- The repository still includes the npm wrapper (`package.json`, `cli.js`) and its npm publishing workflow. GitHub release publication currently triggers both the PyPI and npm workflows.
- The existing v1.2.0 tag predates this change set. This candidate proposes Python 2.0.0 for the breaking batch API and CSV whitespace semantics; public release and packaging channels require an explicit decision.

## [0.1.1] — 2026-05-18

### Fixed
- CSV reader now respects custom delimiter (`--csv-delimiter` / `csv_delimiter`).
  Previously the delimiter was only applied to CSV output; input reads always
  used comma, producing incorrect field parsing for pipe/tab-delimited files.
- `get_reader()` now accepts `**kwargs`, enabling format-specific reader options.
- `convert()` passes delimiter to the reader when input format is CSV.

### Added
- CLI tests for `validate --format` and `validate --format --schema` combinations.
- Roundtrip test for pipe-delimited CSV read→write→read cycle.

### Changed
- Version bumped to 0.1.1 (bugfix release).

## [0.1.0] — Initial Release

### Added
- CLI commands: `convert`, `batch`, `schema`, `validate`, `formats`.
- Format support: CSV, JSON, JSONL, YAML, Parquet, Avro (Protobuf optional).
- Streaming row-by-row conversion for CSV, JSONL, and Avro.
- Schema inference and validation with strict mode.
- Batch directory conversion with recursive glob support.
- Rich terminal output with progress feedback.
- CI/CD integration with exit-code-based validation.
