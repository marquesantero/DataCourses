# Data Ingestion with Databricks SQL and PySpark

A marketplace sends three batches of order events. Some rows are malformed, others are retries, and one order has two conflicting versions. Build a pipeline that can explain each decision and recover from a partial failure without counting revenue twice.

[Field notes for 21 investigations](Field_notes.md) · Choose a separate schema for each implementation. Record the path and batch ID before uploading files.

**[Open the main notebook](Data_Ingestion_with_Databricks.ipynb)** · [Download the notebook](https://raw.githubusercontent.com/marquesantero/DataCourses/main/data-ingestion/Data_Ingestion_with_Databricks.ipynb) · [Start the hands-on labs](START_HERE.md)

## What you need

You should be comfortable with joins, aggregation, and basic SQL. The main notebook has 21 modules and 21 exercises. Its examples use small, self-contained datasets. For the end-to-end labs, clone or download this folder and keep its structure intact. Use a development workspace with Unity Catalog, compatible serverless compute, and permission to create lab objects and write to a volume. Check quotas and costs before deploying resources.

## Choose a path

1. **[Workspace and Lakeflow Jobs](docs/01_workspace.md)** · Import the notebooks, load the files, pass parameters between tasks, and compare a master notebook with a parent job.
2. **[Declarative Automation Bundles](docs/02_bundle.md)** · Authenticate the CLI, validate the bundle, and deploy and run the same workflow from a terminal. Start in this directory, next to [databricks.yml](databricks.yml).
3. **[PySpark with SQL](docs/04_pyspark.md)** · Implement Bronze and Silver using DataFrames. Compare results with the SQL pipeline and try Auto Loader with a checkpoint.

Use [the operations guide](docs/03_operations.md) to investigate discrepancies and practice recovery. The [data guide](data/README.md) describes the fixtures. Try each exercise before opening the [worked solutions](exercises/Solutions.md).

[All courses](../README.md) · [Português](https://github.com/marquesantero/Cursos/tree/main/ingestao-databricks)
