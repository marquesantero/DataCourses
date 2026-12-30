# Your first ingestion run

**Choose your stopping point.** To work through a single session, finish `l001` and record the acceptance results. To practice recovery, process all three batches in order and replay `l002`. Save the batch ID and expected phase separately in your [run log](Field_notes.md).

Read the [main notebook](Data_Ingestion_with_Databricks.ipynb) for the concepts. Then choose the [Workspace guide](docs/01_workspace.md) or the [bundle guide](docs/02_bundle.md) for the full pipeline. The [PySpark path](docs/04_pyspark.md) uses the same data and a separate schema.

## Prepare the lab

1. From this directory, run `python3 tools/check_data.py`. It checks 23 files against [the manifest](data/manifest.json) and calculates the expected results locally.
2. Choose a dedicated schema. SQL defaults to `course_ingestion_ui` for manual runs and `course_ingestion_dev` for the development bundle. PySpark uses `course_ingestion_py_ui` or `course_ingestion_py_dev`. Adjust the catalog for your workspace.
3. Run [00_prepare_environment](labs/00_prepare_environment.ipynb) or the setup job. Confirm the destination before writing. Upload the contents of [data/input](data/input/) to the `input` directory of the `landing` volume. Preserve paths such as `landing/input/orders/l001/`. Check that all parts of a batch have arrived before starting it.

## Run and verify

Process the batches in order. For each batch, run Bronze, Silver, and Gold, inspect the audit output, then run [the acceptance notebook](labs/50_acceptance_and_operations.ipynb) for the current phase.

- **l001** · 8 Bronze rows, 3 quarantined rows, 5 ledger versions, and 195.00 in paid revenue.
- **l002** · 16 Bronze rows, 6 quarantined rows, 9 ledger versions, and 280.00 in paid revenue.
- **l003** · 23 Bronze rows, 7 quarantined rows, 12 ledger versions, and 230.00 in paid revenue.

Replay `l002` after `l003`. Keep `phase=l003` for the acceptance check. Verify that the latest values still hold. If they change, use the [recovery guide](docs/03_operations.md) before you continue.

## Explore further

Try [file formats](labs/06_read_formats.ipynb), [COPY INTO](labs/07_copy_into.ipynb), [backfill and governance](labs/90_backfill_and_governance.ipynb), or [Auto Loader](labs/pyspark/15_autoloader_pyspark.ipynb). The [optional Lakeflow pipeline](pipelines/orders.sql) uses its own data under [data/pipeline](data/pipeline/). Check compute and permission requirements before running it.
