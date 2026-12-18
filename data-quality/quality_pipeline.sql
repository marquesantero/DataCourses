-- SQL source for Lakeflow Spark Declarative Pipelines. See module 11.
-- Adjust the catalog and schema of the source table if necessary.
CREATE OR REFRESH MATERIALIZED VIEW dq_observed (
  CONSTRAINT no_local_error EXPECT (size(errors)=0),
  CONSTRAINT known_destination EXPECT
    (destination IS NOT NULL AND destination IN ('ISOLATE','CANDIDATE')) ON VIOLATION FAIL UPDATE
) AS SELECT batch,event,version,errors,warnings,destination
FROM workspace.course_quality_sql.dq_evaluated WHERE cutoff='DEADLINE';

CREATE OR REFRESH MATERIALIZED VIEW dq_candidates (
  CONSTRAINT eligible EXPECT (destination='CANDIDATE') ON VIOLATION DROP ROW
) AS SELECT * FROM dq_observed;

CREATE OR REFRESH MATERIALIZED VIEW dq_quarantined AS
SELECT * FROM dq_observed WHERE destination='ISOLATE';
