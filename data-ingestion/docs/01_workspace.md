# Track 1 | Workspace, SQL notebooks and Lakeflow Jobs

**First run** · Work through `l001` manually before creating a job. Keep the [run log](../Field_notes.md) open. Once you can trace the nine input lines to eight Bronze rows, let the job pass the same parameters for you. If you rerun that batch, expect the stored counts to stay the same.

To run Bronze and Silver with DataFrames, follow the companion guide to [ingestion with PySpark and SQL](04_pyspark.md).

## 1. Import and prepare

1. Create a working directory in Workspace. Import `00_prepare_environment`, `05_job_context`, `10_bronze_orders`, `20_silver_orders`, `30_gold_revenue`, `40_audit` and `50_acceptance_and_operations`. Set Python as the default language of `05_job_context` and SQL for the other notebooks in this list.
2. Connect to serverless notebook compute. This guide assumes support for `VARIANT`, SQL scripting, and DDL parameter markers in Databricks SQL or recent runtime versions equivalent to DBR 18.0+. Pure SQL examples can run on a SQL warehouse if the default language and every cell use SQL. The task values step requires notebook compute with Python.
3. From the notebook's Edit menu or parameter control, create text widgets `catalog=workspace`, `schema=course_ingestion_ui`. Use the authorized catalog in your workspace.
4. Run `00_prepare_environment` in order. Confirm volume `workspace.course_ingestion_ui.landing`. If the administrator has created a schema for you, skip the schema creation cell and run the next cell to select it. Confirm that you can create tables and upload and read data in the volume.
5. In Catalog Explorer, open volume `landing`. Create `input/orders/l001`, `input/orders/l002` and `input/orders/l003`. Upload the files belonging to each directory. Confirm their names and sizes against `data/manifest.json`. Upload notebooks to Workspace and data files to the volume.

[Import notebooks](https://docs.databricks.com/aws/en/notebooks/notebook-export-import) · [Files in volumes](https://docs.databricks.com/aws/en/volumes/volume-files) · [Widgets](https://docs.databricks.com/aws/en/notebooks/widgets) · [Markers and DDL](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-parameter-marker).

## 2. Run directly to debug a step

Create or adjust the `catalog` and `schema` text widgets through each SQL notebook's parameter controls. Add the specific widgets in the table below. Sessions are independent. Run `10`, `20`, `30`, and `40`, then `50`, starting with `l001`. For each subsequent batch, update `batch_id`, the `source_path` folder, the new attempt's `run_id`, and the acceptance check's `phase`.

| Notebook | Additional parameters |
|---|---|
| 10 Bronze | `batch_id=l001` and `source_path=/Volumes/workspace/course_ingestion_ui/landing/input/orders/l001/` |
| 20 Silver | `batch_id=l001` |
| 30 Gold | `batch_id=l001` |
| 40 Audit | `batch_id=l001`, `run_id=manual-001`, `state_bronze=SUCCESS`, `state_silver=SUCCESS`, `state_gold=SUCCESS` |
| 50 Accept | `phase=l001` |

If you change a widget value, rerun the notebook from the beginning. Temporary views created by cells may still reflect previous values. In SQL notebooks, `:batch_id` represents a value and `IDENTIFIER(:table_name)` represents the name of an object. Prefer these mechanisms over constructing filters with string concatenation.

## 3. Configure the DAG in Lakeflow Jobs

Create a job called Order Ingestion UI with maximum concurrent runs set to 1 and queueing enabled. Set three job parameters: `catalog=workspace`, `schema=course_ingestion_ui` and `batch_id=l001`. Add the following Notebook tasks. Choose serverless compute to run the workflow.

| Task | Notebook | Depends on | Task Parameters |
|---|---|---|---|
| `context` | `05_job_context` | start | job parameters |
| `bronze` | `10_bronze_orders` | `context` | `source_path = {{tasks.context.values.source_path}}` |
| `silver` | `20_silver_orders` | `bronze` | job parameters |
| `gold` | `30_gold_revenue` | `silver` | job parameters |
| `audit` | `40_audit` | `bronze`, `silver`, `gold` | Mappings below |

In `audit`, select **All done** to execute after the terminal states of dependencies. List these parameters in the task:

```text
run_id      = job-{{job.run_id}}
state_bronze = {{tasks.bronze.result_state}}
state_silver = {{tasks.silver.result_state}}
state_gold   = {{tasks.gold.result_state}}
```

Job parameters propagate to tasks with key–value parameters. If names collide, the job parameter takes precedence. That is why `source_path` appears only in the Bronze task. The workflow exchanges durable data through tables and passes only the input path as a task value. For manual execution, use the path displayed by `05_job_context` and enter it in the Bronze widget; `taskValues.set` publishes the value only in a Jobs context. Temporary views remain in the notebook session that created them.

Run with **Run now with different parameters**, varying `batch_id`. Run acceptance checks for l001, then l002 and l003. A repair run can reuse the previous successful result of a task that is not rerun. If parameters change, inspect the entire dependency chain before repairing so you do not combine data from different batches. Start a new run for another batch.

[Job parameters](https://docs.databricks.com/aws/en/jobs/job-parameters) · [Dynamic values](https://docs.databricks.com/aws/en/jobs/dynamic-value-references) · [Pass task values](https://docs.databricks.com/aws/en/jobs/task-values).

## 4. Compare Run Job and master notebook

**Parent job.** Create another job, set `batch_id`, add a Run Job task pointing to Order Ingestion UI, and forward `batch_id={{job.parameters.batch_id}}`. The child job maintains its own DAG and failure history. The Run Job task interface allows parameter configuration, but inheritance and names must be reviewed at each boundary. In this lab, keep the child job's default catalog and schema. Avoid cycles and chains of more than three levels of Run Job tasks.

**Master notebook.** Import `Notebook_Master.ipynb` and `Notebook_Child.ipynb` into the same folder. Run the master after ingestion. It demonstrates passing three strings with `dbutils.notebook.run` and returning JSON from `dbutils.notebook.exit`. If you ran the PySpark lab, enter the same schema in the master. The child reads the persisted decisions. If the import changes the child's name, adjust the path widget. Use a nonexistent batch value to observe the master's validation of the child's response.

`%run` executes the referenced notebook inline. Use a dedicated cell. This mechanism is useful for demonstrations and prototypes sharing context. The documentation restricts passing widget arguments through `%run` to notebooks connected to a cluster. For production workflows, use explicit dependencies and avoid hiding the DAG in inline inclusions.

[Run Job tasks](https://docs.databricks.com/aws/en/jobs/tasks/run-job) · [Notebook orchestration](https://docs.databricks.com/aws/en/notebooks/notebook-workflows).

## 5. Practice with file formats and COPY INTO

Upload the `data/formats/` tree to `landing/formats/` in the volume of the selected schema. Use Catalog Explorer or, if you already authenticated the CLI according to the [bundle guide](02_bundle.md), run this command from the course directory:

```bash
python3 tools/upload_data.py --profile course --catalog workspace --schema course_ingestion_ui --group_id formats
```

In [06_read_formats](../labs/06_read_formats.ipynb), point the widget `root_path` to `/Volumes/workspace/course_ingestion_ui/landing/formats/` or to the path corresponding to your schema. In [07_copy_into](../labs/07_copy_into.ipynb), use the same `catalog` and `schema` widgets as during preparation. The notebook derives the path from the `landing/formats/csv/` subfolder. Run validation, the first load, then replay the same set of files.

## 6. Reprocess a window after Gold

Open [90_backfill_and_governance](../labs/90_backfill_and_governance.ipynb) after publishing Gold. Set the schema widgets to the namespace containing your Silver and Gold tables. The lab rebuilds the window in an isolated copy and compares both sides with `EXCEPT ALL`.

## 7. Try the optional declarative pipeline

The pipeline uses Unity Catalog and serverless compute in the `ADVANCED` Lakeflow edition, with AUTO CDC and expectations. Free Edition documentation specifies a quota of one active pipeline per type. Check the region, quota, and account permissions before attempting this optional lab. [Requirements for serverless pipelines](https://docs.databricks.com/aws/en/ldp/serverless) · [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations).

Upload `data/pipeline/orders/` to `landing/pipeline/orders/`. To observe progress, start with `01_baseline.json`, run an update, and repeat it without uploading new files. Then add one file at a time in numerical order and trigger an update after each addition. Wait for each update to finish before querying the state. In the UI, create a Lakeflow Spark Declarative Pipeline targeting the course schema or another isolated schema. Use triggered mode, serverless compute, and an edition supporting AUTO CDC and expectations. Point to `pipelines/orders.sql` as the source. Import it into Workspace as SQL source or create a SQL file from the pipeline containing that code. In the pipeline configuration, set `course.orders_path` to the volume path of the `orders/` folder and `spark.sql.session.timeZone` to `UTC`.

The pipeline creates objects with the `pl_` prefix: file-based Bronze, the filtered event table, SCD1 current state, SCD2 history, and a revenue materialized view. `04_expectations.json` contains a negative amount. Find the event in Bronze and look for a violation of the `order_contract` expectation in pipeline metrics. This path uses files separate from the batch lab, with consistent record images per sequence. Examine the metrics of each update. Confirm totals of 195.00 after the baseline, 280.00 after `02_changes.json`, and 230.00 after `03_delays.json`. After processing `04_expectations.json`, revenue remains 230.00 because the rule drops the negative-value event from the typed output. Avoid changing `course.orders_path` while reusing an existing checkpoint. To test another source, create another pipeline or plan a deliberate refresh.

[Streaming tables](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-streaming-table) · [AUTO CDC](https://docs.databricks.com/aws/en/ldp/cdc) · [Pipeline configuration](https://docs.databricks.com/aws/en/ldp/properties).
