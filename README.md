# DataCourses

Hands-on courses for people who build, analyze, and maintain data products. Each course pairs short explanations with runnable examples, exercises, and worked solutions. Start with a question, predict what the code will do, then check your reasoning against the result.

**English** · [Português](https://github.com/marquesantero/Cursos)

## Course catalog

### Data engineering and analytics

- **[Advanced Databricks SQL in Practice](databricks-sql/)** · Investigate join fanout, query nested data, apply CDC, recover Delta tables, and read query plans. For experienced SQL users.
- **[Data Ingestion with Databricks SQL and PySpark](data-ingestion/)** · Build a replayable order pipeline in the workspace and deploy it with Declarative Automation Bundles. Compare SQL and DataFrame implementations.
- **[Data Modeling and Metrics with Databricks](data-modeling/)** · Explain why Sales and Finance report different numbers for the same month. Build a dimensional model and trace each published metric to its source.
- **[Data Quality in Practice](data-quality/)** · Catch errors that cancel out in a total. Backtest thresholds, measure the Data Quality Tax, and decide when to publish or block a delivery.

## How to use the courses

1. Open a course folder and read its README for prerequisites, setup, and the first notebook.
2. Work in a separate practice environment. Check the destination before running cells that create or replace tables.
3. Try the exercises before reading the solutions. Use the notebook's contents to revisit a specific technique later.

## Keep a record of your work

Each course includes a Markdown worksheet you can copy before opening Databricks. Use it to trace [a SQL result](databricks-sql/Field_notes.md), [a pipeline run](data-ingestion/Field_notes.md), [a financial close](data-modeling/Field_notes.md) or [a release decision](data-quality/Field_notes.md). The examples use synthetic data. Amounts marked **R$** refer to Brazilian reais, the currency of the source records.

## Contribute

[Report a problem or suggest an improvement](https://github.com/marquesantero/DataCourses/issues/new/choose). To contribute a course, [share your idea](https://github.com/marquesantero/DataCourses/issues/new?template=new-course.yml) or follow the [submission guide](CONTRIBUTING.md#add-a-course). Read our [code of conduct](CODE_OF_CONDUCT.md) and [security policy](SECURITY.md).
