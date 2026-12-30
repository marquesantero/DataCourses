# Worked solutions

[Course notebook](../Data_Ingestion_with_Databricks.ipynb) · [Run log](../Field_notes.md)

Use the same batch and phase as the exercise. When your result differs, trace one order through the pipeline before rerunning the job.

### Solution 01 — Environment and permissions

Run `SELECT current_catalog(), current_schema(), current_version()` in the chosen environment. In Free Edition, start with `workspace.course_ingestion_ui` and `workspace.course_ingestion_dev` if workspace is the authorized catalog. The `05_job_context` task requires Python on notebook compute; Bronze, Silver, Gold, and audit use SQL as the default notebook language. Confirm support for parameter markers in DDL and volumes in your environment.

**Evidence to keep** · The two paths use separate destinations. The Python context step runs on notebook compute, and the transformation notebooks use SQL.

### Solution 02 — Choice of approach

For 50 CSVs received monthly and validated by manifest, COPY INTO or READ_FILES with batch fingerprinting are reasonable options. For high continuous volumes, Auto Loader with a streaming table provides incremental processing and checkpoints. Compare latency limits, file discovery, and object retention. In both cases, deduplicate by business identity if the producer can resend events.

**Evidence to keep** · Explain discovery cost, incremental state, reprocessing, and business identity.

### Solution 03 — Minimum privileges

Uploader: USE CATALOG, USE SCHEMA, and WRITE VOLUME on the source. Job: read the volume, access containing objects, write to lab tables, and run notebooks. A provisioning identity can create the schema and volume and grant necessary privileges. Analyst: access to the reporting schema and SELECT on the appropriate Gold views. Check inherited grants before sharing the view.

**Evidence to keep** · Each identity has privileges on the necessary objects. The Gold reader does not receive read access to quarantine or landing.

### Solution 04 — JSON and physical rows

Input NDJSON files contain one document per line, apart from the deliberately introduced invalid record. The `formats/multiline_json/catalog.json` sample represents an array of two objects spanning several physical lines. In `06_read_formats`, `multiLine => true` lets you read both objects. Do not use a multiline JSON file's physical line count as its document count.

**Evidence to keep** · Explain why physical lines, JSON elements, and table rows depend on the format.

### Solution 05 — Immutability of delivery

Compare the observation with the original manifest. A cryptographic hash or checksum of each file's content reveals byte-level changes. The Bronze fingerprint records aggregate hash, count, and source. Correct the producer and publish another batch with a new version if content changes intentionally. Avoid relying solely on the modification timestamp to identify content.

**Evidence to keep** · Compare the manifest signature or fixed hash, protect the first version, and record the correction in a new batch.

### Solution 06 — COPY INTO and the SKU key

In a new destination, the first `COPY INTO` loads four rows and the second loads zero. The total is four, with three distinct SKUs. A1 has two observations because it appears in two files. To determine stock state, use business ordering supplied by the source, not the physical position of a file.

```sql
SELECT COUNT(*) AS rows, COUNT(DISTINCT sku) AS skus FROM lab_copy_inventory;
```

**Evidence to keep** · The repeated copy inserts zero rows; the total remains four in a newly created table. A1 has two records.

### Solution 07 — Schema drift and rejection threshold

Preserve `coupon` in raw JSON. Before including it in Silver, update the contract and test consumers. For an `amount` that cannot be converted, record `INVALID_AMOUNT` and route the row to quarantine.

- **2 out of 10 rejected.** The 20% rate reaches the review threshold in section 17.01. Notify the team. If the other validations pass, publish the accepted rows.
- **10 out of 10 rejected.** Block publication. The lab workflow already treats total rejection as a failure.
- **0 rows read.** The rate is undefined. Suspend publication until you check the manifest and confirm that an empty delivery was expected.

**Evidence to keep** · Separate schema compatibility from business quality. Make it clear when Gold should be blocked or flagged.

### Solution 08 — Classify the conflict

l002 contains record images with amounts 56.00 and 99.00 for key 1005/2. Because version 2 of order 1005 does not yet exist in the ledger, both are classified as `CONFLICT_IN_BATCH`. l003 delivers 999.00 for 1001/1, but version 1 was already accepted with 100.00. This discrepancy is classified as `CONFLICT_HISTORY`. Redelivery of the original image remains `REPLAY`.

```sql
SELECT batch_id, reason, order_id, seq_no FROM quarantine_orders
WHERE reason LIKE 'CONFLICT%' ORDER BY batch_id, order_id, seq_no, file;
```

**Evidence to keep** · The first case is an internal conflict for a new version. The second violates a known historical version.

### Solution 09 — Tombstones

Order 1003 is deleted at sequence 2 and order 1008 is deleted at sequence 1. Replaying sequence 1 of 1003 does not lower the destination version. The D event for 1008, without a preceding I event, establishes a tombstone. The `WHERE NOT deleted` filter excludes both keys from Gold.

**Evidence to keep** · Show which sequence was retained for each key and which event was ignored.

### Solution 10 — Backfill window

Use the `[2026-01-02, 2026-01-04)` window. Read all corresponding active Silver records and replace the slice in a single operation. Compare the rebuilt state with the reference state using `EXCEPT ALL` in both directions. Run only on a copy of the lab. An incorrectly empty input can also delete the slice, so verify completeness first.

**Evidence to keep** · Reconciliation shows no extra or missing rows. Complete source data for both days is required because missing data can also be removed.

### Solution 11 — Parameter scopes

The bundle target resolves `schema`. The job or operator chooses `batch_id` for the run; `context` produces `source_path` as a task value; and `{{job.run_id}}` supplies `run_id` in audit. The Bronze notebook receives the path as `:source_path` and binds it to the READ_FILES call. SQL reads these values, while key resolution occurs outside the query.

**Evidence to keep** · The schema comes from the target or job default, the batch comes from the run, the path comes from a task value, and the execution ID comes from the run identifier.

### Solution 12 — DAG in the workspace

Configure the tasks named `context`, `bronze`, `silver`, `gold`, and `audit`, using the references from the UI guide. The path published in `context` for l001 ends in `/input/orders/l001/`. For l001, there are 8 Bronze rows, 3 rejected rows, and 5 versions attributed to the batch. `audit` uses `ALL_DONE` to record failure states after the steps finish.

**Evidence to keep** · The diagram matches the configured workflow. The audit row uses the same batch and run ID that appear in Jobs.

### Solution 13 — Master notebook or Run Job?

Use Jobs for a production workflow with a schedule, dependencies, observability, and recovery. Use `dbutils.notebook.run` for imperative invocation when the workflow genuinely needs to open notebooks dynamically. The child reads decisions already persisted in Delta and returns a small JSON payload with counts. Use Run Job to compose two jobs with their own DAGs and versioned parameters.

**Evidence to keep** · Show which states are durable, how the child returns a value, and how an operator identifies failures and resumes execution.

### Solution 14 — Literal task value

Confirm that the `context` producer publishes the `source_path` key during an actual run, that `context` is a Bronze dependency, that the task name and key are correct, and that the string is configured in Notebook task > Parameters. Do not insert `{{...}}` into notebook SQL; use `:source_path`. Also check whether a job parameter with the same key overrides the task parameter.

**Evidence to keep** · Check task key, depends_on, task value name, context language, and consumer task configuration. The `:source_path` marker is in SQL.

### Solution 15 — Incremental streaming

With only `01_baseline.json`, declarative Bronze reads five events. Repeating the update with the same checkpoint does not ingest new rows. The arrival of `02_changes.json` adds four rows, one of which is a D event. The current-state table updates order 1001 to 120.00 and removes order 1003 from the active state. Declarative Gold reaches 280.00 after the second delivery. In `04_expectations.json`, the expectation `order_contract` drops the negative-value event from the typed output. It remains in Bronze.

**Evidence to keep** · The same file does not add rows on replay. The second delivery changes the state of order 1001 in declarative Silver.

### Solution 16 — Snapshots and implicit deletions

Compare snapshots of equal coverage and confirm completeness before interpreting an absence as a delete. Retain the version, source timestamp, and coverage criteria. A snapshot filtered to one region cannot remove keys from other regions. AUTO CDC FROM SNAPSHOT compares complete snapshots in sequence. In the SQL interface for the pipeline, use `WITH VERSION` to select the next version with each update. Preserve the source data so the comparison can be repeated.

**Evidence to keep** · Compare keys from complete snapshots and retain version, coverage, and completeness evidence.

### Solution 17 — ERP and API

For an ERP with deletes, prefer managed CDC when the source and connectivity are supported. Combine an initial snapshot with the log position. Check primary keys, retention, and DDL handling. For an API, use managed authentication, paginate using a cursor, enforce the rate limit, record each page and its checkpoint, and publish a manifest at the end. Repeating a request can duplicate delivery; upsert or deduplicate using the correct key and version.

**Evidence to keep** · For each source, explain keys, progress, recovery, retention, secret handling, and the completeness signal.

### Solution 18 — Immutability incident

Run this scenario only in a disposable namespace. The first run's fingerprint represents the original content. Adding `addition_forbidden.jsonl` to the same folder changes the signature and must fail in Bronze. The job blocks Silver and Gold and can record the attempt's state in audit. Restore the immutable source or register a new delivery; never edit the fingerprint to silence the error.

**Evidence to keep** · The same batch ID does not receive the new content. Publish a correction only after deciding the appropriate batch and business version.

### Solution 19 — Retention and SLA

If consumers can stop for seven days, allow additional time beyond those seven days for reading the log/CDF and resuming the load. In a Lakeflow pipeline, `pipelines.cdc.tombstoneGCThresholdInSeconds` is 604800 seconds. This threshold retains tombstones (delete markers) for seven days before they can be removed. For an expected five-day delay, that leaves a two-day margin. Check that the margin also covers failure repair time. The 30-day retention must cover the data owner's requirements and sources needed for backfills. Checkpoints help with recovery but cannot preserve a removed source.

**Evidence to keep** · Separate input retention, tombstone retention, log/file retention, and credentials. Explain how consumers resume after an outage.

### Solution 20 — Test, promote, and recover

Use local data checks, bundle validation, and a smoke test in the real environment. Test complete execution, replay, delayed arrivals, conflicts, and a failure followed by recovery. Promote an identified commit after acceptance. When rolling back code, assess schema changes that have already persisted. To repair data, compare a previous version or recalculate the affected range. Time travel and RESTORE depend on retention.

**Evidence to keep** · Distinguish local validation, Databricks testing, repair, source replay, and table restoration within retention limits.

### Solution 21 — Project acceptance results

After l003, Silver contains 8 current-state records, of which 6 are active, 12 ledger versions, 23 Bronze rows, and 7 rejections. Gold totals 230.00. Replaying l002 does not lower applied sequences or resurrect deleted records. Order 1002 remains REFUNDED. In notebook 50, use `phase=l003` after this replay.

```sql
SELECT COUNT(*) AS physical, COUNT_IF(NOT deleted) AS active,
       SUM(amount) FILTER (WHERE NOT deleted AND status = 'PAID') AS revenue
FROM silver_orders;
```

**Evidence to keep** · The state contains 8 physical records, 6 active records, and revenue of 230.00. Explain why replay and delayed arrivals are different cases.
