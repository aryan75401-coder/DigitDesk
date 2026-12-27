WITH counts AS (
    SELECT model, batch, COUNT(*) AS total,
           SUM(truth <> prediction) AS mistakes, SUM(review) AS queued,
           SUM(CASE WHEN review = 0 AND truth <> prediction THEN 1 ELSE 0 END) AS escaped
    FROM predictions GROUP BY model, batch
)
SELECT model, batch, total, mistakes, queued, escaped,
       ROUND(100.0 * (total - mistakes) / total, 2) AS accuracy_pct,
       ROUND(100.0 * queued / total, 2) AS review_pct,
       ROUND(100.0 * escaped / NULLIF(total - queued, 0), 2) AS accepted_error_pct
FROM counts ORDER BY model, batch;
