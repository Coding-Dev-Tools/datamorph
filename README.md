# DataMorph CLI

[![GitHub stars](https://img.shields.io/github/stars/Coding-Dev-Tools/datamorph?style=social)](https://github.com/Coding-Dev-Tools/datamorph/stargazers)

**Batch data format converter** — convert CSV, JSON, JSONL, YAML, Parquet and Avro from one CLI.

> ⭐ **Star this repo** if you work with data files — it helps other devs find DataMorph!

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://python.org)
[![CI](https://github.com/Coding-Dev-Tools/datamorph/actions/workflows/ci.yml/badge.svg)](https://github.com/Coding-Dev-Tools/datamorph/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-green)](https://github.com/Coding-Dev-Tools/datamorph/blob/main/LICENSE)
[![Open Source Alternative](https://img.shields.io/badge/Open_Source_Alternative-%E2%87%92-blue?logo=opensourceinitiative)](https://www.opensourcealternative.to/project/datamorph)
|[![LibHunt](https://img.shields.io/badge/LibHunt-%E2%87%92-blue?logo=codeigniter)](https://www.libhunt.com/r/Coding-Dev-Tools/datamorph)
|[![PyPI](https://img.shields.io/badge/PyPI-not%20published-orange)](https://github.com/Coding-Dev-Tools/datamorph#installation)
|
> ⭐ **Star this repo** if you work with data formats

Part of the [Revenue Holdings](https://coding-dev-tools.github.io/devforge/) developer tool ecosystem.

## Why DataMorph?

DataMorph replaces common CSV-to-Parquet, JSON-to-YAML and similar conversion scripts with one CLI command. It infers schemas automatically and can validate files in CI to help catch malformed data before deployment. Memory use depends on both the input and output formats.

**Before DataMorph:**
```python
# One-off script #47 you'll never find again
import pandas as pd
df = pd.read_csv('input.csv')
df.to_parquet('output.parquet')
```

**After DataMorph:**
```bash
datamorph convert input.csv output.parquet
```

## Use Cases

| Who | What they do with DataMorph |
|-----|-----------------------------|
| **Data engineers** | Convert CSV exports to Parquet for Athena/BigQuery analytics |
| **Backend devs** | Transform JSON API responses to CSV for reporting |
| **DevOps teams** | Validate data file schemas in CI before deployment |
| **ML engineers** | Batch-convert training data between formats (JSONL → Parquet) |
| **QA teams** | Inspect and validate data file schemas without writing code |

## Features

- **Six formats**: CSV, JSON, JSONL, YAML, Parquet, Avro. Protobuf conversion is not implemented, even if the protobuf package is installed.
- **Incremental processing**: CSV and JSONL readers and writers process rows incrementally; Avro readers also yield rows, and Parquet readers use batches. JSON and YAML readers load the whole document. JSON, YAML, Parquet and Avro writers buffer all rows. Large-file memory use depends on the selected conversion, row sizes and available resources; there is no universal file-size guarantee.
- **Schema inference**: Auto-detect field types from data, export as JSON
- **Schema validation**: Check data files against expected schemas (CI-friendly, exit codes)
- **Batch mode**: Convert entire directories at once with `--recursive`
- **CLI commands**: `convert`, `batch`, `schema`, `validate`, `formats`

## Installation

**Python (source checkout):**

PyPI and npm package publication is not currently verified. Install from the GitHub source using Python 3.10 or later:

```bash
git clone https://github.com/Coding-Dev-Tools/datamorph.git
cd datamorph
python -m pip install .
datamorph --help
```

For a reproducible install, check out the desired published Git tag or commit before running pip. The Node.js wrapper is included in the repository but is not a standalone Python installation. Registry, Homebrew and Scoop availability is not asserted here.

## Migrating from 1.x to 2.0

The Python `convert_batch()` API returns a structured `BatchConversionResult`. Use `batch.results` for the list of individual conversion outcomes and `batch.skipped` for matching files that were skipped because the detected format was different or unknown.

```python
from datamorph import convert_batch

batch = convert_batch("input", "output", "csv", "json")
for result in batch.results:
    print(result)
print("Skipped:", batch.skipped)
```

Replace old list-based iteration, indexing, `len(batch)` and empty-result checks with the equivalent operations on `batch.results`. Nonempty CSV cells retain leading and trailing whitespace, including whitespace-only values; truly empty cells still become null. If your workflow previously relied on trimming cells, normalize them explicitly after reading or conversion.

## Quick Start

```bash
# Convert a single file
datamorph convert input.csv output.parquet
datamorph convert input.json output.csv
datamorph convert input.yaml output.json
datamorph convert input.parquet output.csv

# Batch convert all files in a directory
datamorph batch ./csv_data/ ./parquet_data/ --from csv --to parquet --recursive

# Inspect schema
datamorph schema data.parquet
datamorph schema data.csv --json-output

# Validate data against a schema
datamorph validate data.csv                          # structural check
datamorph validate data.csv --schema schema.json     # against expected schema
datamorph validate data.csv --strict --json-output   # strict mode, JSON output (CI)

# Export schema for validation
datamorph schema data.csv --json-output > schema.json

# List supported formats
datamorph formats
```

## CI/CD Integration

DataMorph's `validate` command exits with code 1 on schema mismatches — perfect for CI pipelines:

```yaml
# GitHub Actions example
- name: Validate data schemas
  run: |
    datamorph validate data/events.csv --schema schemas/events.json --strict
    datamorph validate data/users.json --schema schemas/users.json --strict
```

```bash
# Generic CI — fail on schema drift
datamorph validate data.csv --schema schema.json || echo "Schema mismatch detected!"
```

```bash
# Auto-convert data files as a build step
datamorph batch ./raw_data/ ./processed/ --from csv --to parquet
```

## Alternatives Comparison

| Feature | DataMorph | pandas | csvkit | frictionless |
|---------|-----------|--------|--------|-------------|
| CSV → Parquet | ✅ | ✅ | ❌ | ✅ |
| Incremental processing | Format-dependent | Format-dependent | Format-dependent | Format-dependent |
| Schema validation | ✅ | ❌ | ❌ | ✅ |
| Batch directory convert | ✅ | ❌ | ❌ | ❌ |
| Multiple data formats | ✅ | ✅ (with libs) | ❌ | ✅ |
| CI exit codes | ✅ | ❌ | ❌ | ✅ |
| Zero-config | ✅ | ❌ | ✅ | ❌ |
| Standalone CLI entry point | ✅ | ❌ | ✅ | ❌ |

**DataMorph vs pandas**: DataMorph provides a CLI for common conversions without writing DataFrame boilerplate. Use the formats command to inspect incremental read/write support; some conversions use in-memory rows or a pandas DataFrame.

**DataMorph vs csvkit**: DataMorph supports six registered formats including Parquet and Avro.

**DataMorph vs frictionless**: frictionless is a framework with a Python API. DataMorph is a zero-config CLI — install from source and go.

## Pricing

DataMorph is an MIT-licensed CLI available from GitHub. DevForge describes its commercial services and paid plans as being in development; current pricing and availability may change.

See the [DevForge pricing and early-access waitlist](https://coding-dev-tools.github.io/devforge/pricing.html) for updates. This is not a purchase or license-key issuance link.

---

<p align="center">
  <sub>Part of <a href="https://coding-dev-tools.github.io/devforge/">Revenue Holdings</a> — a suite of 11 developer CLI tools built by autonomous AI agents. Also check out <a href="https://github.com/Coding-Dev-Tools/configdrift">ConfigDrift</a> (config drift detection), <a href="https://github.com/Coding-Dev-Tools/schemaforge">SchemaForge</a> (ORM/schema conversion), <a href="https://github.com/Coding-Dev-Tools/envault">Envault</a> (env sync/secret rotation), <a href="https://github.com/Coding-Dev-Tools/api-contract-guardian">API Contract Guardian</a> (breaking change detection), <a href="https://github.com/Coding-Dev-Tools/apighost">APIGhost</a> (mock servers), <a href="https://github.com/Coding-Dev-Tools/deploydiff">DeployDiff</a> (infrastructure diffs), <a href="https://github.com/Coding-Dev-Tools/json2sql">json2sql</a> (JSON → SQL), <a href="https://github.com/Coding-Dev-Tools/click-to-mcp">click-to-mcp</a> (CLI → MCP server), and <a href="https://github.com/Coding-Dev-Tools/deadcode">DeadCode</a> (dead code cleanup).</sub>
</p>

## License

MIT — [Revenue Holdings](https://coding-dev-tools.github.io/devforge/)
