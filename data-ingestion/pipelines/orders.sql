-- Add this SQL file as a source in a Lakeflow pipeline.
-- pipeline configuration: course.orders_path = /Volumes/<catalog>/<schema>/landing/pipeline/orders/
-- The source supplies one full image per order and sequence number.

CREATE OR REFRESH STREAMING TABLE pl_bronze_orders
AS SELECT event_id, order_id, seq_no, operation, created_at, status, channel, amount,
          _rescued_data, _metadata.file_path AS file
FROM STREAM READ_FILES(
  '${course.orders_path}', format => 'json',
  schema => 'event_id STRING, order_id BIGINT, seq_no BIGINT, operation STRING, created_at STRING, status STRING, channel STRING, amount STRING, coupon STRING',
  schemaEvolutionMode => 'rescue', rescuedDataColumn => '_rescued_data'
);

CREATE OR REFRESH STREAMING TABLE pl_events_orders (
  CONSTRAINT key_present EXPECT (
    event_id IS NOT NULL AND event_id <> ''
    AND order_id IS NOT NULL AND order_id > 0 AND seq_no IS NOT NULL AND seq_no > 0
  ) ON VIOLATION DROP ROW,
  CONSTRAINT order_contract EXPECT (
    operation IS NOT NULL AND operation IN ('I', 'U', 'D')
    AND amount IS NOT NULL AND amount >= 0 AND created_at IS NOT NULL
    AND channel IS NOT NULL AND channel IN ('APP', 'WEB')
    AND status IS NOT NULL AND status IN ('PAID', 'PENDING', 'CANCELED', 'REFUNDED')
    AND _rescued_data IS NULL
  ) ON VIOLATION DROP ROW
) AS SELECT TRIM(event_id) AS event_id, order_id, seq_no, UPPER(operation) AS operation,
            TRY_CAST(created_at AS TIMESTAMP) AS created_at, UPPER(status) AS status, UPPER(channel) AS channel,
            CASE WHEN amount RLIKE '^-?[0-9]+([.][0-9]{1,2})?$'
                 THEN TRY_CAST(amount AS DECIMAL(18,2)) END AS amount, _rescued_data
FROM STREAM(pl_bronze_orders);

CREATE OR REFRESH STREAMING TABLE pl_orders_scd1
TBLPROPERTIES ('pipelines.cdc.tombstoneGCThresholdInSeconds' = '604800');

CREATE FLOW pl_apply_orders AS AUTO CDC INTO pl_orders_scd1
FROM STREAM(pl_events_orders)
KEYS (order_id)
APPLY AS DELETE WHEN operation = 'D'
SEQUENCE BY seq_no
COLUMNS * EXCEPT (operation, _rescued_data)
STORED AS SCD TYPE 1;

CREATE OR REFRESH STREAMING TABLE pl_orders_scd2
TBLPROPERTIES ('pipelines.cdc.tombstoneGCThresholdInSeconds' = '604800');

CREATE FLOW pl_history_orders AS AUTO CDC INTO pl_orders_scd2
FROM STREAM(pl_events_orders)
KEYS (order_id)
APPLY AS DELETE WHEN operation = 'D'
SEQUENCE BY seq_no
COLUMNS * EXCEPT (operation, _rescued_data)
STORED AS SCD TYPE 2;

CREATE OR REFRESH MATERIALIZED VIEW pl_revenue
AS SELECT CAST(created_at AS DATE) AS order_day, channel,
          COUNT(*) AS orders_active, COUNT_IF(status = 'PAID') AS paid_orders,
          COALESCE(SUM(amount) FILTER (WHERE status = 'PAID'), 0) AS paid_revenue
FROM pl_orders_scd1 GROUP BY CAST(created_at AS DATE), channel;
