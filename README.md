# E-commerce sales lakehouse

**Databricks · PySpark · Delta Lake · SQL**

How much did customers spend across mobile and web when orders arrived in seven currencies? This academic case study turns daily order files and inconsistent product records into a line-level sales model. It keeps the original currency beside a comparable INR amount and preserves the distinction between orders and items.

![Pipeline](architecture/pipeline.svg)

## What the data showed

| Recovered input, August–October 2025 | Local audit |
|---|---:|
| Daily CSV files | 92 |
| Unique order lines | 183,378 |
| Mobile lines | 100,988 (55.1%) |
| Website lines | 82,390 (44.9%) |
| USD lines | 22,123 |

The stored academic Gold count agrees with the independent source count. Counts alone cannot establish join completeness. [Findings and assumptions](docs/business_insights.md)

## How it works

1. **Bronze** reads five reference feeds and daily order lines as strings, recording file paths and ingestion times.
2. **Silver** standardizes codes, measurements, dates and channel labels. It deduplicates order lines by order ID and sequence.
3. **Gold** enriches products and customers, builds calendar keys and calculates tax-inclusive amounts. A SQL view connects lines to products and dates for monthly and product reporting.

[Architecture and ERD](docs/architecture.md) · [Field definitions](docs/data_dictionary.md) · [Validation](docs/data_quality_checks.md)

## Run the local example

With Python 3.10+ at the repository root, run

```sh
python3 src/audit.py
python3 -m unittest discover -s tests
```

The synthetic fixture contains three rows. Two unique lines remain after removing one repeated row, totaling INR 1,688. This local check exercises the monetary rules. [Databricks setup](docs/setup_instructions.md) covers the complete pipeline.

## Implementation and evidence

The academic assets included seven notebooks, saved cell results, a reporting view and prompts for Genie. This repository contains an independent, documented reimplementation with a [notebook entry point](notebooks/run_lakehouse.ipynb), [PySpark stages](src/pipeline.py), [reporting view](sql/reporting.sql) and [analytical SQL](sql/analysis.sql). The local audit and tests ran successfully. The rewritten Databricks workflow and hosted CI have not been executed. No verified dashboard export was available.

Full refreshes simplify replay but reread all 92 daily files. The rewrite broadcasts seven exchange rates. No runtime gain has been measured. Next steps include incremental file tracking, deterministic conflict handling, automated quality gates and a dashboard reconciled to the fact table.

**Key learning** — A clean sales measure depends on the order-line key, conversion date and rounding policy. An inner join can silently remove valid sales when reference data is incomplete.

**Portfolio author** — Deep Patel, MS in Information Technology and Management, UT Dallas. [Academic provenance and changes](docs/project_methodology.md)
