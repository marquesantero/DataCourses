# Track 2 | Declarative Automation Bundles

To run Bronze and Silver with DataFrames, follow the companion guide to [ingestion with PySpark and SQL](04_pyspark.md).

## 1. Understanding the project

DAB is also the acronym used for the previous name, Databricks Asset Bundles. The bundle synchronizes the code and defines the resources. The operating state follows in volume, Delta tables and checkpoint pipeline. Load the data explicitly after preparation. The bundle excludes `data/`, the theoretical notebook and the synchronization documentation.

- `databricks.yml` defines the design and targets `dev` and `staging`.
- `resources/jobs.yml` declares the preparation, ingestion and parent job.
- `resources/pipeline.yml` defines declarative pipeline in triggered mode.
- `labs/` contains the same notebooks used in the interface. The paths of the tasks are related to the YAML that declares them.
- `pipelines/orders.sql` is the source of pipeline and should be edited as SQL code of pipeline.

**Choose an identity and a namespace.** The course assumes an existing `workspace` catalog. The `dev` target uses `course_ingestion_dev`, and `staging` uses `course_ingestion_staging`. Approval here is another lab. For real environments, set `workspace.host`, the correct workspace/catalogue, `permissions`, an approved execution identity and `mode: production` according to governance. Do not share the same schema between parallel executions or between manual job and bundle.

[Overview of bundles](https://docs.databricks.com/aws/en/dev-tools/bundles) · [Configuration reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference).

## 2. Authenticate and validate

Use the current Databricks CLI. In the terminal, enter the folder where `databricks.yml` is. Exchange the example host for the address of workspace. The OAuth U2M login goes through the browser. If your account does not provide suitable authentication for CLI or deploy, the front of workspace uses the same notebooks.

```bash
databricks -v
databricks auth login --host https://YOUR-WORKSPACE.cloud.databricks.com --profile course
databricks current-user me --profile course
databricks bundle validate -t dev --profile course
databricks bundle summary -t dev --profile course
databricks bundle deploy -t dev --profile course
```

Review name, target, resources, source of code and identity after validating. A valid schema YAML does not prove permissions or that SQL compiles in its version of the engine. Deploy includes the optional pipeline definition. The jobs do not have an automatic schedule and the pipeline is fired manually. Check the requirements of section 5. If the account does not allow you to create bundle resources, use [Workspace script](01_workspace.md) to run notebooks.

## 3. Prepare and load files

```bash
databricks bundle run -t dev --profile course prepare_ingestion
python3 tools/upload_data.py --profile course --catalog workspace --schema course_ingestion_dev --group_id input
```

The script uses `databricks fs mkdir` and `databricks fs cp` in `dbfs:/Volumes/...` paths and compares the remote bytes when uploading fails by existing file. It refuses differences and preserves already published files. See Catalog Explorer after the first load. The `path` that the notebooks read uses `/Volumes/...`, without `dbfs:`.

```bash
databricks bundle run -t dev --profile course --params batch_id=l001 ingestion_orders
databricks bundle run -t dev --profile course --params batch_id=l002 ingestion_orders
databricks bundle run -t dev --profile course --params batch_id=l003 master_ingestion
```

After each SQL run, open [50_acceptance_and_operations](../labs/50_acceptance_and_operations.ipynb) in Workspace and report the target catalog, `schema=course_ingestion_dev` and the newly applied phase. If you use another target, use the schema of this target. Check 195.00, 280.00 and 230.00. When reapplying l002 after l003, keep `phase=l003`.

Job defaults come from `${var.catalog}` and `${var.schema}` in the deploy. `--params batch_id=...` goes for the run. The `bronze` task receives `{{tasks.context.values.source_path}}`, evaluated in Jobs. In the notebook, SQL reads `:source_path`. If you need to change the catalog by target, set the bundle variable and keep the same values in `validate`, `deploy`, `run` and when sending the data. For a variable set on the CLI, use `--var catalog=your_catalog`.

[bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands) · [Parameters in bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/job-parameters) · [File commands](https://docs.databricks.com/aws/en/dev-tools/cli/reference/fs-commands).

## 4. Run additional labs in the bundle schema

If running formats labs, use the same schema in upload and notebooks:

```bash
python3 tools/upload_data.py --profile course --catalog workspace --schema course_ingestion_dev --group_id formats
```

Open [06_read_formats](../labs/06_read_formats.ipynb) with `root_path=/Volumes/workspace/course_ingestion_dev/landing/formats/`. [07_copy_into](../labs/07_copy_into.ipynb), report `catalog=workspace` and `schema=course_ingestion_dev`. After Gold, use these same parameters in [90_backfill_and_governance](../labs/90_backfill_and_governance.ipynb) to test reprocessing.

## 5. Run the optional declarative pipeline

pipeline uses Unity Catalog and serverless in edition `ADVANCED` of Lakeflow, with AUTO CDC and expectations. The Free Edition documentation provides for a quota of an active pipeline per type. Check the region, quota and permissions of your account before performing this optional practice. [Requirements for pipelines serverless](https://docs.databricks.com/aws/en/ldp/serverless) · [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations).

```bash
python3 tools/upload_data.py --profile course --catalog workspace --schema course_ingestion_dev --group_id pipeline
databricks bundle run -t dev --profile course pipeline_orders
```

The previous command loads the four files before updating. To study microincrements, load one file at a time by Catalog Explorer and run pipeline between uploads. The `course.orders_path` configuration is fixed by target and uses Spark's configuration interpolation in SQL code of pipeline. Databricks also offers SQL named configurable parameters per update. In this example, keep the path and checkpoint associated with the same font. [pipelines parameters](https://docs.databricks.com/aws/en/ldp/parameters?language=SQL).

## 6. Promote changes with control

1. In a branch, change only SQL and the resource configuration that needs to change. Review column compatibility in downstream.
2. Run local checks, `bundle validate`, and do the dev test with the three batches and a reapplication. Check Runtime, tasks and acceptance exits.
3. Deploy in `staging` with another schema after supply. Run acceptance and compare decisions and totals. In Free Edition, the pipeline implanted in another target can compete for the share of active pipelines with dev. If necessary, do the promotion of jobs and notebooks, and test the declarative practice in one target at a time.
4. In production, run the deploy by authorized CI identity. Prefer OAuth M2M or identity federation according to environment. Protect deploy pipeline and review of changes. Separate the deploy from running a backfill.
5. To reverse code, deploy the previous commit after evaluating compatibility with already written data. Revert code does not automatically revert tables, checkpoints or external effects. `bundle destroy` removes bundle-managed resources in target. Tables and volumes created by the notebook preparation should have cleaning evaluated separately. Open the summary before operating persistent resources.

[CI/CD with bundles](https://docs.databricks.com/aws/en/dev-tools/ci-cd) · [Deploy Modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes) · [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations).
