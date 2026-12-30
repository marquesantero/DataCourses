# Order ingestion with PySpark and SQL

**First comparison** · Keep SQL and PySpark in separate schemas. Run `l001` in both, then check the file name, row hash and decision for each rejected record. The two pipelines can agree on revenue while disagreeing on what went into quarantine.

This path uses the same files and course contract. Each batch is immutable. Bronze preserves raw text, Silver records a decision for each row, and the ledger retains one record image per order and sequence. Gold calculates revenue only for active, paid orders.

## 1. Read your first DataFrame

Start with the next section to prepare the schema and load the files. In Silver, compare `20_silver_cdc_pyspark` with `20_silver_orders`. You can feed it from either PySpark Bronze or SQL Bronze as long as you use the same schema and batches.

- `select` and `withColumn` describe projections and new columns. `where` filters rows and `join` combines DataFrames.
- `groupBy(...).agg(...)` counts distinct record images per version. `Window.partitionBy(...).orderBy(...)` chooses a row within each key using explicit ordering.
- `count`, `first` and `show` trigger execution. In this lab, `first` returns only the aggregate fingerprint row to the driver.
- `merge_dataframe` writes only necessary changes. In `sql` mode, the source is prepared in a DataFrame and passed through a temporary view to MERGE. In `delta_api` mode, the DataFrame is passed directly to `DeltaTable.merge`.

Use a Python notebook on recent Databricks compute with PySpark 4, VARIANT, and Delta support. The serverless path uses `engine_merge=sql` by default. For the `delta_api` alternative, use compute with `delta.tables.DeltaTable.forName` and `merge` support. In serverless, confirm Spark Connect compatible APIs for your environment before switching the engine. The notebook checks API availability before writing. [PySpark functions](https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/functions.html) · [MERGE in Delta](https://docs.databricks.com/aws/en/delta/tutorial) · [Serverless](https://docs.databricks.com/aws/en/compute/serverless/limitations).

## 2. Run in the workspace

1. Import `labs/pyspark/` and SQL notebooks `00_prepare_environment` and `30_gold_revenue`. Preserve default languages. To use Bronze SQL in the first comparison, also import `10_bronze_orders`.
2. Prepare `workspace.course_ingestion_py_ui` with `00_prepare_environment`. Adjust the catalog according to your account permissions. Upload the same batches from `data/input/orders/` to the `landing` volume, following the [Workspace guide](01_workspace.md). The schema should begin with `course_ingestion_py`. Use a dedicated schema for each experiment and one writer at a time.
3. In each notebook use the same catalog and schema. Run `10_bronze_batch_pyspark`, `20_silver_cdc_pyspark`, `30_gold_revenue` and `50_acceptance_pyspark` in order. The first three receive `batch_id`. The acceptance notebook detects the expected phase from the highest sealed batch or accepts an explicit `phase`.
4. Run the full workflow with `l001`, then `l002`, and finally `l003`. Inspect the acceptance results after each batch. To use SQL Bronze, also supply `source_path` with the batch folder path and its trailing slash.
5. In Lakeflow Jobs, create a DAG with four Notebook tasks and the same dependencies. Configure the job parameters `catalog`, `schema`, `batch_id`, `phase=auto`, and `engine_merge=sql`. To compare the two workflows in Jobs, add `schema_sql` with the SQL lab schema already at the same phase. Set maximum concurrent runs to 1 and keep queuing enabled. For a parent job, add a **Run Job** task passing `batch_id={{job.parameters.batch_id}}` to the child job.

The master and child notebook example in the [Workspace guide](01_workspace.md) remains useful for studying `dbutils.notebook.run`. On the DAG path, each task receives job parameters and reads persistent Unity Catalog tables. Temporary DataFrames and views stay in the session that created them.

## 3. Run the same DAG with the bundle

Use the authentication steps in the [bundle guide](02_bundle.md). The `dev` target defines `course_ingestion_py_dev`, and `staging` defines `course_ingestion_py_staging`. The default catalog is `workspace`.

```bash
databricks bundle validate -t dev --profile course
databricks bundle deploy -t dev --profile course
databricks bundle run -t dev --profile course prepare_ingestion_pyspark
python3 tools/upload_data.py --profile course --catalog workspace --schema course_ingestion_py_dev --group_id input

databricks bundle run -t dev --profile course --params batch_id=l001 ingestion_orders_pyspark
databricks bundle run -t dev --profile course --params batch_id=l002 ingestion_orders_pyspark
databricks bundle run -t dev --profile course --params batch_id=l003 master_ingestion_pyspark
```

The parent job forwards the batch, and the child retains its own catalog, schema, and write-engine parameters. To compare with the SQL path in the same catalog, pass the two parameters separated by a comma, as in `databricks bundle run -t dev --profile course --params batch_id=l003,schema_sql=course_ingestion_dev ingestion_orders_pyspark`. Both schemas need to be in the same phase. To change the PySpark schema for deployment, configure the bundle's `schema_pyspark` variable and use the same name during upload. [Job parameters in bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/job-parameters).

## 4. Five acceptance checks

1. **Reconciliation.** The accumulated revenue must advance from 195.00 to 280.00 and then 230.00. Also check cumulative counts of 8, 16, and 23 Bronze rows and 3, 6, and 7 rejections. A correct sum can hide errors that offset each other.
2. **Parity.** After each batch, enter `schema_sql` in `50_acceptance_pyspark`. The comparison uses `exceptAll` in both directions to check current state, versions, Gold, and the decision for each row, identified by batch, filename, and hash. Full paths and operational timestamps are excluded from the contract comparison. In l002, confirm two within-batch conflict decisions for 1005/2 and one replay decision. In l003, confirm the historical conflict for 1001/1.
3. **Recovery.** In a disposable schema, complete l001 and load Bronze for l002. In the PySpark Silver notebook for l002, run only through section 03, which records decisions. In a separate session, try publishing Gold for l002 and observe that it is blocked. Then run the entire Silver notebook for the same batch. Recalculate Gold and run the l002 acceptance checks.
4. **Replay.** After l003, replay l002 and run acceptance checks with `phase=l003`. Revenue remains 230.00. Tombstones 1003/2 and 1008/1 remain in the state. Gold publication depends on Silver validation.
5. **Incident at source.** In a disposable schema, use the incident sample to change a sealed batch according to the [operations guide](03_operations.md). The next Bronze run must reject the change. Use a new delivery identity for an intentional source correction.

## 5. Auto Loader with checkpoint

Use notebook `15_autoloader_pyspark` or job `autoloader_pyspark`. In the PySpark schema's volume, create `streaming/demo/input/` and upload only `l001/part_01.jsonl`. Run the notebook, repeat without uploading new files, then run again after adding `l001/part_02.jsonl`. Expected physical row counts are 7 → 7 → 9. With a bundle, run `databricks bundle run -t dev --profile course autoloader_pyspark` after each upload step.

The experiment uses a dedicated destination `py_stream_demo` and a checkpoint in the volume. The `experiment` value changes the source, destination, and checkpoint together. This allows recovery tests without reusing a checkpoint from a different source. After the lab, stop the job before cleaning up experiment objects and directories. [Auto Loader](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader) · [Streaming serverless](https://docs.databricks.com/aws/en/compute/serverless/streaming).

**Exercise.** Upload a copy of Part 01 under a different name in the disposable experiment. What changes in streaming Bronze? Where must you validate business keys?

**Solution.** A copy at another path is a new file. It adds rows to Bronze despite the checkpoint. In Silver, validate versions and record images by order, using an explicit replay and conflict policy. To inspect exact copies only, compare row hashes and file paths.
