# Data Quality in Practice

The store recorded two payments of R$120 and R$80. The bank statement shows R$110 and R$90. Both totals are R$200. Would you release the reconciliation?

You’ll investigate individual payments, decide when to warn or block a delivery, and calculate the **Data Quality Tax**. Compare the cost of letting defects through with the cost of investigating too many false alarms.

[Field notes for 15 investigations](Field_notes.md) · Write down what Treasury needs to decide, the cutoff time and the evidence you would accept.

**[Start with the SQL notebook](Data_Quality_in_Practice.ipynb)** · [Download the notebook](https://raw.githubusercontent.com/marquesantero/DataCourses/main/data-quality/Data_Quality_in_Practice.ipynb)

## First session

This intermediate-to-advanced course assumes familiarity with SQL filters, joins, and aggregation. The notebook introduces window functions and quality checks as you need them. It contains 15 modules, 34 exercises with worked solutions, and a final project.

1. [Import the notebook](https://docs.databricks.com/aws/en/notebooks/notebook-export-import) in Databricks and select **SQL**. Use a SQL warehouse or compute with Unity Catalog, Delta, and VARIANT support. The notebook creates its own synthetic data.
2. Run **0.02a–0.02f** in order. The default destination is `workspace.course_quality_sql` and the session uses UTC. If needed, change the catalog or select an existing practice schema where you can create tables and views. Confirm that the `dq_` names are available.
3. In **0.03**, look for `true`, `2`, and `20`. The totals agree, two payments differ, and their absolute differences add up to R$20. Determining the financial loss requires evidence of how the data was used.

**Can I use Run all?** Yes, after checking your destination. Rerunning the notebook replaces lab objects and resets the release log in **9.01**. To resume later, run **0.02a** and **0.02c–0.02f**. Cleanup and deliberate failure examples are in Markdown.

## Learning path

- **0–5** · Define a data contract, detect missing, repeated, or corrected events, and reconcile payments against an independent reference.
- **6–7** · Set thresholds, assess delays, and compare the cost of three control policies on the same population.
- **8–10** · Inject defects, replay a Delta write, and backtest alert thresholds on historical data.
- **11–13** · Simulate Lakeflow expectations, investigate anomalies, and practice incident response.
- **14** · Decide whether to publish a replacement delivery. Prove your checks catch offsetting errors.

## Optional labs

- **[PySpark](Data_Quality_PySpark_Labs.ipynb)** · Use a separate Python notebook with PySpark 4. Start with six products and compare full and incremental audits on two million items. The live streaming exercise needs a writable test volume.
- **[Lakeflow pipeline](quality_pipeline.sql)** · Follow **11.03** before cleanup. Read `dq_evaluated` and publish to a separate schema. Check the pipeline edition and permissions. Expect 14 observed records, 8 candidates, and 6 quarantined records.
- **[Contract as code](contract_ci/README.md)** · In **11.09**, test delays of 899, 900, and 901 seconds. Run five tests locally with Python 3.10+ or use the bundle to compare the contract with Spark in a development workspace.

[Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations) · Check available compute, permissions, and cost before starting optional labs.

[All courses](../README.md) · [Português](https://github.com/marquesantero/Cursos/tree/main/qualidade-dados-databricks)
