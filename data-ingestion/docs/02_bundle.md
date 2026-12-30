# Track 2 | Declarative Automation Bundles

**Before deploying** · Open a terminal in the folder containing `databricks.yml`. If you use VS Code, its integrated terminal works too. Verify the workspace, profile and target together. A successful deployment creates or updates resources. You still need to upload the files and start a run.

To run Bronze and Silver with DataFrames, follow the companion guide to [ingestion with PySpark and SQL](04_pyspark.md).

## 1. Understanding the project

You may see the older name, Databricks Asset Bundles, in existing projects. The bundle synchronizes the code and defines the resources. Operational state resides in volumes, Delta tables, and pipeline checkpoints. Load the data explicitly after preparation. The bundle excludes `data/`, the main instructional notebook, and documentation from synchronization.

- `databricks.yml` defines the project and targets `dev` and `staging`.
- `resources/jobs.yml` declares the preparation, ingestion, and parent jobs.
- `resources/pipeline.yml` defines the declarative pipeline in triggered mode.
- `labs/` contains the same notebooks used in the UI. Task paths are relative to the YAML file declaring them.
- `pipelines/orders.sql` is the pipeline source and should be edited as pipeline SQL code.

**Choose an identity and a namespace.** The course assumes an existing `workspace` catalog. The `dev` target uses `course_ingestion_dev`, and `staging` uses `course_ingestion_staging`. Staging here is a separate lab. For real environments, set `workspace.host`, the correct workspace and catalog, `permissions`, an approved execution identity and `mode: production` according to governance. Do not share the same schema between parallel executions or between a manually configured job and a bundle.

[Overview of bundles](https://docs.databricks.com/aws/en/dev-tools/bundles) · [Configuration reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference).

## 2. Authenticate and validate

Use the current Databricks CLI. In the terminal, change to the directory containing `databricks.yml`. Replace the example host with your workspace URL. OAuth U2M login opens the browser. If your account does not support authentication for the CLI or bundle deployment, the Workspace path uses the same notebooks.

```bash
databricks -v
databricks auth login --host https://YOUR-WORKSPACE.cloud.databricks.com --profile course
databricks current-user me --profile course
databricks bundle validate -t dev --profile course
databricks bundle summary -t dev --profile course
databricks bundle deploy -t dev --profile course
```

Review the name, target, resources, code source, and execution identity after validation. Valid YAML does not prove that permissions are adequate or that SQL compiles on the engine version. Deployment includes the optional pipeline definition. The jobs have no automatic schedule, and the pipeline is triggered manually. Check the requirements in section 5. If your account cannot create bundle resources, use the [Workspace guide](01_workspace.md) to run notebooks.

## 3. Prepare and load files

```bash
databricks bundle run -t dev --profile course prepare_ingestion
python3 tools/upload_data.py --profile course --catalog workspace --schema course_ingestion_dev --group_id input
```

The script uses `databricks fs mkdir` and `databricks fs cp` in `dbfs:/Volumes/...` paths and compares remote bytes if an upload fails because the file already exists. It rejects differences and preserves already published files. Inspect Catalog Explorer after the first upload. The `path` used by notebooks starts with `/Volumes/...`, without `dbfs:`.

```bash
databricks bundle run -t dev --profile course --params batch_id=l001 ingestion_orders
databricks bundle run -t dev --profile course --params batch_id=l002 ingestion_orders
databricks bundle run -t dev --profile course --params batch_id=l003 master_ingestion
```

After each SQL run, open [50_acceptance_and_operations](../labs/50_acceptance_and_operations.ipynb) in Workspace and enter the target catalog, `schema=course_ingestion_dev`, and the newly applied phase. If you use another target, enter that target's schema. Check 195.00, 280.00 and 230.00. When reapplying l002 after l003, keep `phase=l003`.

Job defaults come from `${var.catalog}` and `${var.schema}` during deployment. `--params batch_id=...` applies to the run. The `bronze` task receives `{{tasks.context.values.source_path}}`, evaluated in Jobs. In the notebook, SQL reads `:source_path`. If you need to change the catalog by target, set the bundle variable and keep the same values in `validate`, `deploy`, `run` and when uploading the data. For a variable set on the CLI, use `--var catalog=your_catalog`.

[Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands) · [Parameters in bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/job-parameters) · [File commands](https://docs.databricks.com/aws/en/dev-tools/cli/reference/fs-commands).

## 4. Run additional labs in the bundle schema

For file format labs, use the same schema for uploads and notebooks:

```bash
python3 tools/upload_data.py --profile course --catalog workspace --schema course_ingestion_dev --group_id formats
```

Open [06_read_formats](../labs/06_read_formats.ipynb) with `root_path=/Volumes/workspace/course_ingestion_dev/landing/formats/`. In [07_copy_into](../labs/07_copy_into.ipynb), enter `catalog=workspace` and `schema=course_ingestion_dev`. After Gold, use these same parameters in [90_backfill_and_governance](../labs/90_backfill_and_governance.ipynb) to test reprocessing.

## 5. Run the optional declarative pipeline

The pipeline uses Unity Catalog and serverless compute in the `ADVANCED` Lakeflow edition, with AUTO CDC and expectations. Free Edition documentation specifies a quota of one active pipeline per type. Check the region, quota, and account permissions before attempting this optional lab. [Requirements for serverless pipelines](https://docs.databricks.com/aws/en/ldp/serverless) · [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations).

```bash
python3 tools/upload_data.py --profile course --catalog workspace --schema course_ingestion_dev --group_id pipeline
databricks bundle run -t dev --profile course pipeline_orders
```

The previous commands upload all four files before updating the pipeline. To study incremental updates, upload one file at a time using Catalog Explorer and run the pipeline between uploads. The target fixes the `course.orders_path` configuration, which uses Spark configuration interpolation in the pipeline SQL. Databricks also offers configurable named SQL parameters per update. In this example, keep the path and checkpoint associated with the same source. [Pipeline parameters](https://docs.databricks.com/aws/en/ldp/parameters?language=SQL).

## 6. Promote changes with control

1. In a branch, change only SQL and the resource configuration that needs to change. Review compatibility with downstream columns.
2. Run local checks, `bundle validate`, and test in dev with the three batches and a replay. Check the runtime, tasks, and acceptance results.
3. Deploy to `staging` in a different, prepared schema. Run acceptance checks and compare decisions and totals. In Free Edition, a pipeline deployed to another target can compete with dev for the active-pipeline quota. If necessary, promote jobs and notebooks and test the declarative lab in one target at a time.
4. In production, deploy using an authorized CI identity. Prefer OAuth M2M or identity federation as appropriate to the environment. Protect the deployment pipeline and change review. Keep deployment separate from running a backfill.
5. To roll back code, deploy the previous commit after evaluating compatibility with data already written. Rolling back code does not automatically revert tables, checkpoints, or external effects. `bundle destroy` removes bundle-managed resources in the target. Evaluate cleanup of tables and volumes created by preparation notebooks separately. Review the summary before operating on persistent resources.

[CI/CD with bundles](https://docs.databricks.com/aws/en/dev-tools/ci-cd) · [Deploy Modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes) · [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations).
