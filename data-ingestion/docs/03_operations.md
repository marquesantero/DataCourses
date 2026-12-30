# Order pipeline operations and recovery

**Start with the first failed task.** If Silver stopped, preserve the run details and check whether it already wrote decisions. Fix the cause, then retry with the same immutable input. A new job run may have a different ID even though the batch is unchanged. Use the [run log](../Field_notes.md) to compare attempts.

## Execution contracts

The producer closes a batch by publishing its manifest and leaving the files unchanged. The local manifest verifies the supplied files byte for byte. Bronze computes a separate fingerprint from the paths and line hashes it actually reads.

- `batch_id` tells you which input to replay.
- `run_id` identifies a job run. For a repair, also record the task attempt.
- `(order_id, seq_no)` identifies an order version across batches.

In the lab, the operator verifies completion of the upload before the first run, and the fingerprint prevents subsequent changes. In production, validate the initial fingerprint against a signed or versioned manifest and allow only one writer per schema. Mutual exclusion must cover all jobs writing to the same destination. Job-level concurrency settings do not coordinate external writers.

Loss of compute during Bronze, Silver, or Gold can leave earlier steps committed. A single-table Delta transaction does not cover the whole DAG. The steps resume from persistent keys. In the project, replaying a batch reuses its fingerprint and recorded decisions. Gold rebuilds its snapshot after verifying that accepted decisions exist in the ledger and that current state matches the latest registered version for each order.

**When does rejection block Gold?** Section 17.01 of the notebook simulates a 20% review threshold. With 2 of 10 rows rejected, the query signals `REVIEW_REQUIRED`. The job in the lab does not apply this alert automatically. It blocks Gold if the batch is missing, Silver is incomplete, or no row was accepted. It also checks the ledger and current state before publishing.

## Incident triage

| Symptoms | Evidence | Action |
|---|---|---|
| Missing source | Path, volume, READ VOLUME, and batch name | Confirm the manifest and folder. Publish missing files before the first attempt. |
| Signature changed | `batch_control` and source digest | Freeze incoming data and reconcile with the producer. Restore the published version or create a new batch for the approved correction. |
| Bronze finished and Silver failed | Decisions, ledger, current state, and task results | Identify the last completed write. Replay Silver with the same batch and run Gold after reconciling state. |
| Schema rejection | JSON and reason in the operator's quarantine | Fix the contract or data in a test environment. Plan a new batch. Protect access to the payload. |
| Version conflict | Key, sequence, and hash in the ledger | Investigate the source system. Never replace an existing record image using an arbitrary tie-breaker. |
| Gold out of sync | `50_acceptance_and_operations`, history, counts | Recalculate snapshot after stabilizing Silver. Reconcile the affected slice and the totals outside it. |
| Growing backlog | Job runs, pipeline progress, pending files | Investigate capacity, small-file arrivals, unprocessed events, and volume growth. |

## Replay, backfill and recovery

- **Delivery replay** uses the same ID and content. The lab expects zero new business effects after complete execution.
- **Data correction** uses a new delivery and a monotonically increasing version. To correct the meaning of a historical version, agree on the policy with the source owner. The lab rejects a change in the same version.
- **Gold backfill** produces a complete data slice for `REPLACE WHERE`. Record half-open date bounds and check the covered days. An empty source can delete the slice. The [backfill notebook](../labs/90_backfill_and_governance.ipynb) operates on a copy.
- **Time travel** reads a retained version. Choose versions or timestamps as appropriate. `DESCRIBE HISTORY ... LIMIT n` shows the latest operations, including other runs. `RESTORE` creates a new write, and CDF consumers may receive the corresponding changes. Verify log and data-file retention.
- **Auto Loader** uses state to identify which files have already been processed. A new checkpoint defines another processing history. A full refresh may require that all necessary files still exist. Run first in an isolated environment.

## Example indicators

| Phase | Cumulative Bronze rows | Cumulative rejections | Ledger versions | Physical state rows | Active | Paid revenue |
|---|---:|---:|---:|---:|---:|---:|
| l001 | 8 | 3 | 5 | 5 | 5 | 195.00 |
| l002 | 16 | 6 | 9 | 6 | 5 | 280.00 |
| l003 | 23 | 7 | 12 | 8 | 6 | 230.00 |

Bronze stores 8 of the 9 rows read in the first batch. The ledger stores accepted versions. In Silver, two delete tombstones remain physically present at the end and are excluded from Gold. `audit_ingestion.versions_assigned_to_batch` records the total history of versions assigned to each batch. To measure new inserts during a replay, use the write metrics for that attempt.

## Evidence package for review

Retain the job/run ID, batch identifier, relevant Delta versions, quality summary, acceptance totals, any override justification, and code version. Share aggregated metrics and avoid exporting outputs that include payloads, email, infrastructure IDs or internal paths. When reporting duration, separate waiting time, query execution and data volume.

## Clean up after the exercises

Stop the lab pipeline, disable triggers, and confirm the test schema used. For bundle resources, use `bundle summary` and review the resources before `bundle destroy`. In SQL, remove views before the tables they reference. You can keep the data to resume the exercises. Removing a managed volume affects your files; treat this removal separately. If you ran the PySpark Auto Loader lab, stop the query before removing the `py_stream_<experiment>` table and experiment folders. If you ran the declarative path, inspect the `pl_*` objects and remove corresponding resources after recording evidence. [Manage Volumes](https://docs.databricks.com/aws/en/volumes/utility-commands).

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

[Delta history](https://docs.databricks.com/aws/en/tables/history) · [Selective Overwrite](https://docs.databricks.com/aws/en/delta/selective-overwrite) · [Pipeline event log](https://docs.databricks.com/aws/en/ldp/monitor-event-logs).
