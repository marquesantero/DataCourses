# Advanced Databricks SQL in Practice

Two orders are worth 200 in total. After a join to the line items, the report says 320. Where did the extra 120 come from? You’ll trace the error, fix the query, and apply the same reasoning to incremental updates, late events, and reports built on Delta tables.

[Field notes for 16 investigations](Field_notes.md) · Choose a report and write down what one row represents before joining any tables.

**[Open the notebook](Advanced_Databricks_SQL.ipynb)** · [Download the notebook](https://raw.githubusercontent.com/marquesantero/DataCourses/main/databricks-sql/Advanced_Databricks_SQL.ipynb)

## Who this is for

This is an advanced course. You should already be comfortable with `SELECT`, filters, joins, aggregation, and CTEs, and have some experience with window functions. The notebook contains 16 modules, 25 exercises with worked solutions, and a final project.

## First session

1. Import the notebook in **Workspace → Import** and select **SQL**. Connect a SQL warehouse or compatible compute.
2. Run **0.01–0.12** in order. The notebook generates a synthetic store with six customers and ten orders. Seven paid orders contribute **780.00** in revenue. Keep the session open to retain the temporary views.
3. Before working with persistent objects, set the catalog and a dedicated lab schema in **0.13–0.15**. Verify the destination. Later cells can replace objects with the `lab_` prefix.
4. Start with the runnable cells. Optional SQL templates are in Markdown. Check the stated runtime, feature availability, permissions, and potential cost before copying a template into a separate cell.

## Where to look

- **Modules 0–2** · Set up the data, try modern SQL syntax, and avoid double counting in joins and windows.
- **Modules 3–7** · Work with nested data, JSON, VARIANT, aggregation, safe conversions, and time series.
- **Modules 8–10** · Ingest files, update Delta tables, recover earlier versions, and handle CDC and slowly changing dimensions. Use **10.07–10.12** to test replay and late events.
- **Modules 11–14** · Read query plans, investigate performance, manage access, write SQL scripts, and evaluate AI responses.
- **Module 15** · Reconcile the store’s metrics and justify the final result. Try the exercises before opening the solutions.

[Notebook import](https://docs.databricks.com/aws/en/notebooks/notebook-export-import) · [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)

[All courses](../README.md) · [Português](https://github.com/marquesantero/Cursos/tree/main/databricks-sql)
