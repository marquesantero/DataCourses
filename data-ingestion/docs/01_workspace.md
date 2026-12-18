# Track 1 | Workspace, SQL notebooks and Lakeflow Jobs

To run Bronze and Silver with DataFrames, follow the companion guide to [ingestion with PySpark and SQL](04_pyspark.md).

## 1. Import and prepare

1. Create a working directory in workspace. Import `00_prepare_environment`, `05_job_context`, `10_bronze_orders`, `20_silver_orders`, `30_gold_revenue`, `40_audit` and `50_acceptance_and_operations`. Set Python as the default language of `05_job_context` and SQL for the other notebooks in this list.
2. Connect serverless notebook compute. The guide assumes support for `VARIANT`, SQL scripting and markers in DDL, according to Databricks SQL or recent Runtime equivalent to DBR 18.0+. The cases of pure SQL Warehouse work when the default language and each cell are SQL. The task values step uses notebook compute with Python.
3. From the Edit menu of notebook or by parameter control, create text widgets `catalog=workspace`, `schema=course_ingestion_ui`. Use the authorized catalog in your workspace.
4. Run `00_prepare_environment` in order. Confirm volume `workspace.course_ingestion_ui.landing`. If you have received a schema created by the administrator, skip cell creation of schema and run the following cell, which selects it. Confirm permissions to create tables and to send and read data in the volume.
5. In Catalog Explorer, open volume `landing`. Create `input/orders/l001`, `input/orders/l002` and `input/orders/l003`. Send the files that belong to each directory. Confirm names and sizes with `data/manifest.json`. Upload of notebooks goes to Workspace. Upload of source files goes to Volume.

[Import of notebooks](https://docs.databricks.com/aws/en/notebooks/notebook-export-import) · [Files in volumes](https://docs.databricks.com/aws/en/volumes/volume-files) · [Widgets](https://docs.databricks.com/aws/en/notebooks/widgets) · [Markers and DDL](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-parameter-marker).

## 2. Run directly to debug a step

Create or adjust the `catalog` and `schema` text widgets in each SQL notebook by controlling parameters. Add the specific widgets from the table below. The sessions are independent. Run `10`, `20`, `30` and `40`, then `50`, first with `l001`. For each subsequent batch, update `batch_id`, the `source_path` folder, the `run_id` identifier of the new attempt and the `phase` of the acceptance check.

| Notebook | Specific entries after catalog and schema |
|---|---|
| 10 Bronze | `batch_id=l001` and `source_path=/Volumes/workspace/course_ingestion_ui/landing/input/orders/l001/` |
| 20 Silver | `batch_id=l001` |
| 30 Gold | `batch_id=l001` |
| 40 Audit | `batch_id=l001`, `run_id=manual-001`, `state_bronze=SUCCESS`, `state_silver=SUCCESS`, `state_gold=SUCCESS` |
| 50 Accept | `phase=l001` |

If you change the value of a widget, reexecute notebook from the start. Temporary views used by cells may be linked to previous values. In SQL notebooks, `:batch_id` represents a value and `IDENTIFIER(:table_name)` represents the name of an object. Prefer these mechanisms to build filters with text concatenation.

## 3. Configure the DAG in Lakeflow Jobs

Create a job called Order Ingestion UI with maximum concurrency 1 and queueing enabled. Set three job parameters: `catalog=workspace`, `schema=course_ingestion_ui` and `batch_id=l001`. Add the tasks below, all of the Notebook type. Choose serverless to play the script.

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

Values of job are propagated to tasks with key–value parameters. In case of collision, the job key takes precedence. That's why `source_path` is only in the Bronze task. The workflow passes durable data through the tables and passes only the input path by task value. In a manual execution, use the path shown by `05_job_context` and fill in the widget of Bronze; the call to `taskValues.set` only publishes the value in Jobs context. Temporary views stay in the notebook session that created them.

Run with **Run now with different parameters**, varying `batch_id`. Run the acceptance checks first in l001, then l002 and l003. A task omitted when repairing a run can reuse the previous conclusion. If the parameters change, check the entire string before repairing to avoid combining different batches data. For another batch, start a new run.

[jobs parameters](https://docs.databricks.com/aws/en/jobs/job-parameters) · [Dynamic values](https://docs.databricks.com/aws/en/jobs/dynamic-value-references) · [Task value pass](https://docs.databricks.com/aws/en/jobs/task-values).

## 4. Compare Run Job and master notebook

**Job master.** Create another job, set `batch_id`, add a Run Job task by pointing to Order Ingestion UI and forward `batch_id={{job.parameters.batch_id}}`. The daughter task maintains its own DAG and catalog of failures. The interface of a Run Job task allows setting parameters, but the inheritance and names need to be reviewed at each border. Keep the catalog names and schema with the job child defaults in this lab. Avoid cycles and chains of more than three levels of Run Job tasks.

**Notebook master.** Import `Notebook_Master.ipynb` and `Notebook_Child.ipynb` into the same folder. Execute the master after ingestion. It demonstrates three strings passing by `dbutils.notebook.run` and JSON return of `dbutils.notebook.exit`. If the practice was in schema PySpark, inform the same schema in master. The child consults the decisions already persisted. If the import changes the child's name, adjust the path widget. Use a non-existent batch value to observe the master check after the child's response.

`%run` executes inline referenced notebook. Use a dedicated cell. This mechanism is useful for demonstrations and prototypes that share the context. The documentation restricts the passage of widget arguments by `%run` to notebooks connected to cluster. For production efforts, use explicit dependencies and avoid hiding DAG in inline inclusions.

[Tasks Run Job](https://docs.databricks.com/aws/en/jobs/tasks/run-job) · [notebooks Orchestration](https://docs.databricks.com/aws/en/notebooks/notebook-workflows).

## 5. Practice with file formats and COPY INTO

Send the `data/formats/` tree to `landing/formats/` in the volume of the selected schema. Use Catalog Explorer or, if you have already authenticated CLI according to [bundle script](02_bundle.md), run this command in the course folder:

```bash
python3 tools/upload_data.py --profile course --catalog workspace --schema course_ingestion_ui --group_id formats
```

In [06_read_formats](../labs/06_read_formats.ipynb), point the widget `root_path` to `/Volumes/workspace/course_ingestion_ui/landing/formats/` or to the path corresponding to your schema. In [07_copy_into](../labs/07_copy_into.ipynb), use the same widgets `catalog` and `schema` of preparation. The notebook derives the path from the `landing/formats/csv/` subfolder. Run the validation, first load and repetition of the same set of files.

## 6. Reprocess a window after Gold

Open [90_backfill_and_governance](../labs/90_backfill_and_governance.ipynb) after publishing Gold. Use the schema widgets that contain your Silver and your Gold. The lab recomposes the window in an isolated copy and compares the two sides with `EXCEPT ALL`.

## 7. Try the optional declarative pipeline

pipeline uses Unity Catalog and serverless in edition `ADVANCED` of Lakeflow, with AUTO CDC and expectations. The Free Edition documentation provides for a quota of an active pipeline per type. Check the region, quota and permissions of your account before performing this optional practice. [Requirements for pipelines serverless](https://docs.databricks.com/aws/en/ldp/serverless) · [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations).

Send `data/pipeline/orders/` to `landing/pipeline/orders/`. To observe progress, start with `01_baseline.json`, run and repeat without upload. Then add one file at a time in the numerical order and fire an update on each addition. Please wait for the update to be completed before consulting the status. In the interface, create a pipeline Lakeflow Spark Declarative Pipelines with destination in the same schema of the course or in another schema isolated. Use triggered mode, serverless, edition enabled for AUTO CDC and expectations, and point to `pipelines/orders.sql` file as source. You can import it as SQL source into workspace or create a SQL file from pipeline with this content. In pipeline Configuration set `course.orders_path` as the volume path to the `orders/` and `spark.sql.session.timeZone` folder as `UTC`.

The pipeline records prefixed objects `pl_`. You will see the Bronze of files, the filtered event table, the SCD1 state, the SCD2 history and the materialized view of revenue. In `04_expectations.json` there is a negative value. Find the event in Bronze and search for expectation `order_contract` violation in pipeline metrics. The track uses separate files from the batch lab, with a consistent sequence image. See the metrics of an update. Compare the total with 195.00 after baseline, 280.00 after `02_changes.json` and 230.00 after `03_delays.json`. After processing `04_expectations.json`, revenue continues at 230.00 because the rule discards the event with negative output value typed. Within pipeline, avoid switching `course.orders_path` into an existing checkpoint. To test another source, create another pipeline or plan a deliberate refresh.

[Streaming tables](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-streaming-table) · [AUTO CDC](https://docs.databricks.com/aws/en/ldp/cdc) · [pipelines Configuration](https://docs.databricks.com/aws/en/ldp/properties).
