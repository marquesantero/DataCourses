# Databricks notebook source
# MAGIC %md
# MAGIC # Lighthouse · Integration test for the DELAY rule
# MAGIC The job fails if the Spark expression disagrees with the approved cases or the local Python function.

# COMMAND ----------

from pyspark.sql import functions as F
from lighthouse_contract import classify, read_contract

contract = read_contract()
cases = [(None, "CHECK_CLOCK"), (-1, "CHECK_CLOCK"), (899, "OK"),
         (900, "OK"), (901, "NOTIFY")]
if (contract["version"], contract["threshold"]) != (1, 900):
    raise ValueError("This definition has not yet been approved for these tests")

# COMMAND ----------

data = spark.createDataFrame(
    [(s, expected, classify(s, contract)) for s, expected in cases],
    "seconds_elapsed LONG, expected STRING, local STRING"
)
elapsed = F.col("seconds_elapsed")
result = data.withColumn(
    "observed",
    F.when(elapsed.isNull() | (elapsed < 0), "CHECK_CLOCK")
     .when(elapsed > contract["threshold"], contract["action"])
     .otherwise("OK")
)
failures = result.where(
    ~F.col("observed").eqNullSafe(F.col("expected"))
    | ~F.col("local").eqNullSafe(F.col("expected"))
)
if failures.limit(1).count():
    failures.orderBy("seconds_elapsed").show()
    raise ValueError("The DELAY rule differs from the reference cases")
print(f"OK · rule {contract['rule']} v{contract['version']} · {len(cases)} cases")
