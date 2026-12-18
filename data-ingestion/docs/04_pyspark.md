# Order ingestion with PySpark and SQL

The track uses the same files and the same course contract. The batch is immutable, the Bronze saves the raw text, the Silver records a decision by row and the ledger saves an image by order and sequence. The Gold calculates revenue only for active and paid orders.

## 1. First contact with DataFrames

Start with the script of the next section, which prepares schema and loads the files. In Silver, read `20_silver_cdc_pyspark` next to `20_silver_orders`. You can feed it with Bronze PySpark or Bronze SQL, provided you use the same schema and the same batches.

- `select` and `withColumn` describe projections and new columns. `where` filters rows and `join` crosses DataFrames.
- `groupBy(...).agg(...)` counts different images per version. `Window.partitionBy(...).orderBy(...)` chooses a row inside each key with explicit order.
- `count`, `first` and `show` fire execution. In this lab, `first` brings only the aggregate row of fingerprint to the driver.
- `merge_dataframe` only records the necessary changes. In `sql` mode, the source is already ready in a DataFrame and passes through a temporary view to MERGE. In `delta_api` mode, DataFrame is passed to `DeltaTable.merge` directly.

Use a Python notebook with compute Databricks recent with PySpark 4, VARIANT and Delta support. The serverless route uses `engine_merge=sql` by default. For the `delta_api` alternative, use compute with `delta.tables.DeltaTable.forName` and `merge` support. In serverless, confirm Spark Connect compatible APIs for your environment before switching the engine. notebook checks access to API before recording. [PySpark functions](https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/functions.html) · [MERGE in Delta](https://docs.databricks.com/aws/en/delta/tutorial) · [Serverless](https://docs.databricks.com/aws/en/compute/serverless/limitations).

## 2. Run in the workspace

1. Import `labs/pyspark/` and SQL notebooks `00_prepare_environment` and `30_gold_revenue`. Preserve default languages. To use Bronze SQL in the first comparison, also import `10_bronze_orders`.
2. Prepare `workspace.course_ingestion_py_ui` with `00_prepare_environment`. Adjust the catalog to what your account allows. Send the same batches of `data/input/orders/` to volume `landing`, following the [Workspace script](01_workspace.md). The schema should start with `course_ingestion_py`. Use an exclusive schema for each experience and one writer at a time.
3. In each notebook use the same catalog and schema. Run `10_bronze_batch_pyspark`, `20_silver_cdc_pyspark`, `30_gold_revenue` and `50_acceptance_pyspark` in order. The first three receive `batch_id`. Acceptance detects the expected phase by the largest sealed batch or accepts explicit `phase`.
4. Make a full pass with `l001`, then `l002` and finally `l003`. Check the acceptance check after each batch. To use Bronze SQL, also inform `source_path` with the batch folder path and final bar.
5. In Lakeflow Jobs, create a DAG with four Notebook tasks and the same dependencies. Configure the parameters of job `catalog`, `schema`, `batch_id`, `phase=auto` and `engine_merge=sql`. To compare two flows in Jobs, add `schema_sql` with the name of schema SQL lab already in the same phase. Set maximum concurrency 1 and keep the queue active. For a parent job, use a task **Run Job** `batch_id={{job.parameters.batch_id}}` to DAG child.

The example of master notebook and child notebook [Workspace script](01_workspace.md) continues to serve to study `dbutils.notebook.run`. On the route by DAG, each task receives job parameters and reads persistent tables in Unity Catalog. Temporary DataFrames and views stay in the session that created them.

## 3. Run the same DAG with the bundle

Use authentication of [bundle script](02_bundle.md). The `dev` target defines `course_ingestion_py_dev`, and `staging` defines `course_ingestion_py_staging`. The default catalog is `workspace`.

```bash
databricks bundle validate -t dev --profile course
databricks bundle deploy -t dev --profile course
databricks bundle run -t dev --profile course prepare_ingestion_pyspark
python3 tools/upload_data.py --profile course --catalog workspace --schema course_ingestion_py_dev --group_id input

databricks bundle run -t dev --profile course --params batch_id=l001 ingestion_orders_pyspark
databricks bundle run -t dev --profile course --params batch_id=l002 ingestion_orders_pyspark
databricks bundle run -t dev --profile course --params batch_id=l003 master_ingestion_pyspark
```

The parent job forwards the batch and the child maintains its own catalog, schema and writing engine parameters. To compare with SQL track in the same catalog, pass the two parameters separated by comma, as in `databricks bundle run -t dev --profile course --params batch_id=l003,schema_sql=course_ingestion_dev ingestion_orders_pyspark`. Both schemas need to be in the same phase. To change schema PySpark in the deploy, configure the bundle `schema_pyspark` variable and use the same name in the upload. [jobs parameters in bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/job-parameters).

## 4. Five Acceptance Checks

1. **Reconciliation.** The accumulated revenue must advance from 195.00 to 280.00 and then 230.00. Check also 8, 16 and 23 rows Bronze accumulated and 3, 6 and 7 rejected. A correct sum can hide compensated losses.
2. **Parity.** After each batch, fill `schema_sql` in `50_acceptance_pyspark`. The comparison uses `exceptAll` in both directions to check status, versions, Gold and the decision of each row, identified by batch, filename and hash. The full path and operational timestamps are out of contract comparison. In batch l002, confirm two conflict decisions in batch for 1005/2 and a replay decision. No l003, confirm the historical conflict of 1001/1.
3. **I'll fix it.** In disposable schema, complete l001 and load the Bronze of l002. In Silver PySpark of l002, run only until section 03, which records the decisions. In a separate session, try to run the Gold of l002 and observe the lock. Then run the entire Silver with the same batch. Recalculate the Gold and check accept l002.
4. **Replay.** After l003, reapply l002 and run the accepted with `phase=l003`. The revenue is at 230.00. The tombstones 1003/2 and 1008/1 remain in the state. The publication Gold depends on the validation of Silver.
5. **Incident at source.** In a disposable schema, use the incident sample to change a sealed batch according to the [operation roadmap](03_operations.md). The next Bronze must reject the amendment. Use a new delivery identity for a deliberate correction of origin.

## 5. Auto Loader with checkpoint

Use notebook `15_autoloader_pyspark` or job `autoloader_pyspark`. In the volume of schema PySpark, create `streaming/demo/input/` and publish only `l001/part_01.jsonl`. Enablece, repeat without publishing and then run another run after adding `l001/part_02.jsonl`. The expected total is 7 → 7 → 9 rows physical. In bundle, turn `databricks bundle run -t dev --profile course autoloader_pyspark` after each upload step.

The experiment uses an exclusive destination `py_stream_demo` and a checkpoint in volume. The `experiment` value changes origin, destination and checkpoint together. This allows testing recovery without reusing checkpoint from a different source. To end the practice, stop job before cleaning the objects and directory of this experiment. [Auto Loader](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader) · [Streaming serverless](https://docs.databricks.com/aws/en/compute/serverless/streaming).

**Exercise.** Post a copy of Part 01 with another name in the disposable experiment. What changes in Bronze of streaming? Where does business key need to be validated?

**Solution.** The copy with another path is a new file. It adds rows to Bronze despite checkpoint. In Silver, validate version and image by order, with explicit policy for replay and conflict. To only inspect the exact copies, compare rows hashes and file paths.
