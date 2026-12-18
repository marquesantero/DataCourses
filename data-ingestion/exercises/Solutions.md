# Worked solutions

### Solution 01 — Environment and permissions

`SELECT current_catalog(), current_schema(), current_version()` in the chosen environment. In Free Edition, start with `workspace.course_ingestion_ui` and `workspace.course_ingestion_dev` if the authorized catalog is workspace. The `05_job_context` task requires Python in compute notebook; Bronze, Silver, Gold and audit have standard SQL language. In the environment you use, confirm support for markers in DDL and Volume.

### Solution 02 — Choice of approach

For 50 CSVs received monthly and validated by manifest, COPY INTO or READ_FILES with fingerprint batch are reasonable choices. For large continuous volume, Auto Loader with streaming table allows incremental and checkpoint. Compare delay limits, file discovery and object retention. In both cases make deduplication by business identity when the producer can resend events.

### Solution 03 — Minimum privileges

Uploader: USE CATALOG, USE SCHEMA and WRITE VOLUME at source. Job: read volume, access containers, write in lab tables and run notebooks. A supply identity can create schema/volume and grant the necessary accesses. Analyst: access to schema consumption and SELECT in the views Gold that compete with it. Test inherited grants before sharing the view.

### Solution 04 — JSON and physical rows

The input NDJSON files have a document per row, save the error entered in exercise. The `formats/multiline_json/catalog.json` sample represents an array with two objects in various physical rows. In `06_read_formats`, `multiLine => true` allows you to obtain both objects. Do not use the physical rows count of a multiline JSON as a document number.

### Solution 05 — Immutability of delivery

Compare the observation to the original manifest. A cryptographic hash or checksum of the contents per file shows byte change. The fingerprint of Bronze records aggregate hash, count and origin. Correct the producer and publish another batch with new version if the content changes on purpose. Avoid using only timestamp modification to recover identity.

### Solution 06 — COPY INTO and the SKU key

In a new destination, the first `COPY INTO` loads four rows and the second loads zero. The total is four and there are three different SKUs. A1 has two observations because it's in two files. For a state of stock, use an informed business order in load, not an order based on physical file position.

```sql
SELECT COUNT(*) AS rows, COUNT(DISTINCT sku) AS skus FROM lab_copy_inventory;
```

### Solution 07 — Schema drift and threshold rejection

Preserve `coupon` in raw JSON. Before including it in Silver, update the contract and test consumers. For an `amount` that cannot be converted, register `INVALID_AMOUNT` and forward row to quarantine.

- **2 out of 10 rejected.** The 20% rate reaches the threshold item review 17.01. Let the team know. If the other validations pass, publish the acceptance check rows.
- **10 out of 10 rejected.** Lock down the publication. The flow of the lab already treats total rejection as a failure.
- **0 rows read.** The rate is indefinite. Suspend the publication until you check the manifest and confirm that an empty delivery was expected.

### Solution 08 — Sort the type of conflict

l002 contains images 56.00 and 99.00 for key 1005/2. Since no version 2 of 1005 exists in ledger, both are in `CONFLICT_IN_BATCH`. l003 brings 999.00 to 1001/1, but version 1 had already been accepted with 100.00. The divergence goes to `CONFLICT_HISTORY`. A re-delivery of the original image continues `REPLAY`.

```sql
SELECT batch_id, reason, order_id, seq_no FROM quarantine_orders
WHERE reason LIKE 'CONFLICT%' ORDER BY batch_id, order_id, seq_no, file;
```

### Solution 09 — Tombstones

1003 is excluded in sequence 2 and 1008 is excluded in sequence 1. The replay of sequence 1 of 1003 does not lower the destination version. The D event of 1008 without previous version I establishes a tombstone. The `WHERE NOT deleted` filter excludes both keys from Gold.

### Solution 10 — Cut of backfill

Use the `[2026-01-02, 2026-01-04)` window. Read all the corresponding active Silver and replace it with a single script. Compare the recomposed state and the reference state with `EXCEPT ALL` in both directions. Run only on the copy of the lab. An incorrectly empty entry can also delete the slice, so completeness must be confirmed before.

### Solution 11 — Scopes of parameters

The target solves `schema` in bundle, job or the operator chooses `batch_id` in run, `context` produces `source_path` as task value and `{{job.run_id}}` originates `run_id` in audit. The notebook Bronze receives the path as `:source_path` and binds it to the call of READ_FILES. SQL reads the values, while the resolution of the transport keys occurs outside the query.

### Solution 12 — DAG in workspace

Set up the tasks with the names `context`, `bronze`, `silver`, `gold`, `audit` and references according to the script UI. The path published in `context` for l001 ends in `/input/orders/l001/`. The case of l001 has 8 rows Bronze, 3 rejected and 5 versions attributed to batch. `audit` has `ALL_DONE` to record failure states after the steps.

### Solution 13 — Notebook master or Run Job?

Use Jobs for a production chain with window, dependencies, observability and recovery. Use `dbutils.notebook.run` as an imperative invocation tool when the flow really needs to open notebooks dynamically. The child consults the decisions already persisted in Delta and returns a small JSON with the counts. Use Run Job for composition between two jobs with graphs and versioned parameters.

### Solution 14 — literal task value

Confirm that the `context` producer posts the `source_path` key in a real run, if `context` is the Bronze dependency, if the task name and key are correct and if the string was placed in Notebook task > Parameters. Do not insert `{{...}}` into the SQL of a notebook. Use `:source_path`. Also check if there is no job parameter with the same key overwriting the task parameter.

### Solution 15 — Incremental Streaming

With only `01_baseline.json`, the declarative Bronze reads five events. Repetition with the same checkpoint does not include new data. The arrival of `02_changes.json` adds four rows, one of which is D. The status table changes 1001 to 120.00 and removes the active state of 1003. The declarative Gold becomes 280.00 after the second part. In `04_expectations.json`, the expectation `order_contract` discards from the output typed the event with negative value. It stays in the Bronze.

### Solution 16 — Snapshots and implicit exclusions

Compare snapshots of the same coverage and confirm completeness before interpreting an absence as delete. Store the version, time of origin and cutout criteria. A filtered snapshot for one region cannot remove keys from the other regions. AUTO CDC FROM SNAPSHOT compares complete snapshots in sequence. In the SQL interface of pipeline, use `WITH VERSION` to select the next version with each update. Preserve the sources to redo the comparison.

### Solution 17 — ERP and API

For ERP with deletes, prefer CDC managed when there is compatible source and connectivity. Combine initial snapshot and log position. Check primary keys, retention and behavior for DDL. For API, use managed authentication, pay per cursor, impose rate limit, record each page and its checkpoint, and publish a manifest at the end. Repeating a request can duplicate delivery; upsert or dedup with the correct key and version.

### Solution 18 — Immutability Incident

Run the scenario only on disposable namespace. The fingerprint of the first execution represents the old content. Add `addition_forbidden.jsonl` in the same folder changes signature and must fail in Bronze. The job blocks Silver/Gold and can record the state of the attempt in the audit. The solution is to return unchanging source or register another delivery, never edit fingerprint to silence the error.

### Solution 19 — Retention and SLA

If consumers can stay still for seven days, ensure margin beyond seven days to read the log/CDF and resume in load. In pipeline Lakeflow, `pipelines.cdc.tombstoneGCThresholdInSeconds` is worth 604800 seconds. This threshold maintains tombstone, the exclusion record, for seven days before it can be removed. For an expected five-day delay, there are two days' margin. Check that the margin also covers the time needed to repair a failure. The 30-day retention needs to cover the data owner's requirements and the sources required for backfills. Checkpoints help with resumption, but do not preserve a removed source.

### Solution 20 — Test, promote, recover

Use local data verification, bundle validation and smoke test in the real environment. Exercise complete execution, repetition, delay, conflict and failure followed by resumption. Promote an identified commit after acceptance. If you do rollback code, evaluate schema changes already persisted. To repair data, compare the previous version or recalculate the affected range. Time travel and RESTORE depend on retention.

### Solution 21 — Accepted from the project

After l003, Silver has 8 records in the state, of which 6 are active, 12 versions in ledger, 23 rows Bronze and 7 rejections. The total of Gold is 230.00. Reapplying l002 does not decrease the applied sequences and does not resurrect any tombstone. The last state of 1002 continues REFUNDED. In notebook 50, use `phase=l003` after this replay.

```sql
SELECT COUNT(*) AS physical, COUNT_IF(NOT deleted) AS active,
       SUM(amount) FILTER (WHERE NOT deleted AND status = 'PAID') AS revenue
FROM silver_orders;
```
