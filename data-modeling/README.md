# Data Modeling and Metrics with Databricks

Sales reports R$450 in January orders. Finance reports R$310 in net cash flow for the same month. Both teams can be right. You’ll trace the R$140 difference from the dashboard to individual orders, payment captures, and refunds.

[Field notes for 9 investigations](Field_notes.md) · Write one sentence that defines an order, a payment event and a delivery.

**[Open the notebook](Data_Modeling_and_Metrics.ipynb)** · [Download the notebook](https://raw.githubusercontent.com/marquesantero/DataCourses/main/data-modeling/Data_Modeling_and_Metrics.ipynb)

## Who this is for

Start here if you can filter, join, and aggregate data in SQL and read a CTE. The later modules cover more advanced analytics engineering work, including validation views, point-in-time comparisons, and idempotent publication with `MERGE`.

## Get started

1. [Import the notebook](https://docs.databricks.com/aws/en/notebooks/notebook-export-import) in Databricks. Select **SQL** and connect compute with Unity Catalog and Delta support.
2. In **0.01**, choose an isolated practice schema. You need permission to use the catalog and schema and create tables and views. The notebook creates or replaces `mod_` objects. Check the destination in **0.02** before writing data.
3. Build the four synthetic source tables in **0.03** and check the counts in **0.04**. The case uses Brazilian reais (R$) and Brazilian state codes. No downloads are required beyond the notebook.
4. Follow the SQL path first. The metric view and AI/BI dashboard activities have separate setup and permission requirements. You can complete the project in SQL.

## Learning path

Nine modules, 18 exercises with worked solutions, and a final project.

- **0–2** · Declare the grain of each table, reproduce a join error, and preserve customer history with SCD Type 2.
- **3–4** · Distinguish transaction dates from arrival dates. Calculate cash flow, cohort metrics, and refund allocations.
- **5–6** · Catch discrepancies that cancel out in a total. Publish an edition of the close and prove a rerun leaves it unchanged.
- **7–8** · Build the dashboard or inspect its datasets in SQL. Explain why a late refund changed February’s close and trace the change back to its source.

[All courses](../README.md) · [Português](https://github.com/marquesantero/Cursos/tree/main/modelagem-databricks)
