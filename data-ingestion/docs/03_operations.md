# Orders flow recovery and operation

## Execution contracts

In production, the producer closes the batch with a manifest and publishes immutable paths. In this course, the manifest provided checks the bytes of the samples; the fingerprint of the lab calculates a signature on the row file and hash pairs observed by Bronze. `batch_id` is a file replay drive. `run_id` is an attempt or run. `order_id + seq_no` is the business identity of a version. In the lab, the operator checks if the upload is complete before the first run, and fingerprint prevents changes after that. For production, make the first validation of fingerprint against a signed/versioned manifest and use a writer by schema. Mutual exclusion shall include all jobs written in the same destination. The concurrency configured in job does not coordinate external writers.

Loss of compute during Bronze, Silver or Gold can leave previous steps confirmed. A single table Delta transaction does not cover the entire DAG. The steps resume from persistent keys. In the project, repeat batch reuses fingerprint and recorded decisions, and Gold rebuilds its snapshot after checking that the acceptance check decisions are in ledger and that the current state is equivalent to the last version registered by order.

**When does rejection block Gold?** The 17.01 item of notebook simulates a 20% revision threshold. With 2 of 10 rows rejected, the query signals `REVIEW_REQUIRED`. The job in the lab does not apply this alert automatically. It blocks Gold if batch is missing, if Silver is incomplete or if no row has been accepted. It also checks the ledger and current state before publishing.

## Incident triage

| Symptoms | Evidence | Action |
|---|---|---|
| Absent origin | Path, volume, READ VOLUME and batch name | Confirm manifest and folder. Publish missing files before first attempt. |
| Signature changed | `batch_control` and digest of origin | Freeze entry and reconcile with the producer. Restore the published version or create new batch for the approved correction. |
| Bronze finished and Silver failed | Decisions, ledger, current status and result of tasks | Review which writing you stopped at. Repeat Silver with the same batch and run Gold after state reconciliation. |
| Rejection of schema | JSON and motif in operator quarantine | Fix contract or data in a test environment. Plan new batch. Protect access to payload. |
| Version Conflict | Key, sequence and hash in ledger | Go to the source system. Never replace an existing image by choosing a draw arbitrarily. |
| Gold out of sync | `50_acceptance_and_operations`, history, counts | Recalculate snapshot after stabilizing Silver. Reconciliate the slice and also the totals outside of it. |
| Growing Backlog | Job runs, pipeline progress, pending files | Investigating capacity, arrival of small files, unprocessed events and volume growth. |

## Replay, backfill and recovery

- **delivery Replay** uses the same ID with the same content. The lab expects zero new business effects after complete execution.
- **Data correction** uses new delivery and monotonic version. To correct the meaning of a historical version, deal with the policy with the owner of the origin. The lab rejects a change in the same version.
- **Gold Backfill** produces a complete clipping for `REPLACE WHERE`. Save Semi-open Date Limits and check covered days. An empty source can delete the slice. The [notebook backfill](../labs/90_backfill_and_governance.ipynb) He operates a copy.
- **Time travel** consults a retained version. Choose operations per version and timestamp. `DESCRIBE HISTORY ... LIMIT n' shows the latest operations, including other executions. `RESTORE` is a new writing and consumers of CDF can receive corresponding changes. Validate log retention and table files.
- **Auto Loader** uses state to find out what's been processed. A new checkpoint defines another processing history. A full refresh may require that all necessary files still exist. Run first in an isolated environment.

## Example indicators

| Phase | accumulated Bronze | Cumulative rejects | Versions in ledger | Physical status | Active | Revenue paid |
|---|---:|---:|---:|---:|---:|---:|
| l001 | 8 | 3 | 5 | 5 | 5 | 195,00 |
| l002 | 16 | 6 | 9 | 6 | 5 | 280,00 |
| l003 | 23 | 7 | 12 | 8 | 6 | 230,00 |

The Bronze stores 8 rows of 9 read in the first batch. ledger stores accepted versions. In Silver, two exclusions remain physically at the end and do not enter Gold. `audit_ingestion.versions_assigned_to_batch` records the total history of versions that entered by batch. To measure new inserts in a replay, use the writing metrics of that attempt.

## Evidence package for review

Save job/run, batch identifier, relevant Delta versions, quality summary, total acceptance, reason for any override and code version. Share aggregated metrics and avoid exporting outputs that include payloads, email, infrastructure IDs or internal paths. When reporting duration, separate waiting time, query execution and data volume.

## Clean up after the exercises

Stop lab pipeline, disable triggers and confirm the schema test used. For bundle resources, use `bundle summary` and review the plan before `bundle destroy`. In SQL, remove views before the tables that feed them. You can keep the data to resume exercises. Removing a managed volume affects your files. Treat this removal separately. If you rotated Auto Loader PySpark, stop the query before removing the `py_stream_<experiment>` table and the experiment folders. If the declarative track has been rotated, inspect the `pl_*` objects and remove the corresponding resources after recording the evidence. [Manage Volumes](https://docs.databricks.com/aws/en/volumes/utility-commands).

```sql
-- Adapt the name of the schema lab. Execute only after you record the evidence.
DROP VIEW IF EXISTS workspace.course_ingestion_ui.quarantine_orders;
DROP VIEW IF EXISTS workspace.course_ingestion_ui.v_revenue_consumption;
DROP TABLE IF EXISTS workspace.course_ingestion_ui.lab_copy_inventory;
DROP TABLE IF EXISTS workspace.course_ingestion_ui.lab_gold_backfill;
DROP TABLE IF EXISTS workspace.course_ingestion_ui.lab_cdf_ingestion;
-- Individual review bronze_orders, decisions_orders, silver_events,
-- silver_orders, gold_revenue_daily, batch_control and audit_ingestion.
```

[History Delta](https://docs.databricks.com/aws/en/tables/history) · [Selective Overwrite](https://docs.databricks.com/aws/en/delta/selective-overwrite) · [pipelines event log](https://docs.databricks.com/aws/en/ldp/monitor-event-logs).
