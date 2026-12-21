-- Seven sample queries. The artificial data ends on 30 November 2026.
SET search_path TO litter, public;

-- Q1. The 10 dirtiest coastal segments
SELECT s.segment_code,
       round(avg(100.0 * v.plastic_count / v.area_m2), 1) AS plastic_per_100m2
FROM survey v
JOIN coastal_segment s ON s.segment_id = v.segment_id
GROUP BY s.segment_code
ORDER BY plastic_per_100m2 DESC
LIMIT 10;

-- Q2. How many reports are within 1 km of a marina?
SELECT count(DISTINCT r.report_id) AS near_marina,
       (SELECT count(*) FROM litter_report) AS all_reports
FROM litter_report r
JOIN coastal_facility f ON ST_DWithin(r.geom, f.geom, 1000)
WHERE f.facility_type = 'marina';

-- Q3. Plastic density by year and month (SDG 14.1.1b)
SELECT extract(year  FROM surveyed_on) AS year,
       extract(month FROM surveyed_on) AS month,
       round(avg(100.0 * plastic_count / area_m2), 1) AS plastic_per_100m2
FROM survey
GROUP BY year, month
ORDER BY year, month;

-- Q4. Average time from report to cleanup
SELECT extract(year FROM r.reported_at) AS year,
       count(*) AS cleaned_reports,
       round(avg(t.completed_at::date - r.reported_at::date), 1) AS average_days
FROM litter_report r
JOIN cleanup_task t ON t.task_id = r.task_id
WHERE t.status = 'completed'
GROUP BY year
ORDER BY year;

-- Q5. Segments polluted again within 60 days after a cleanup
SELECT s.segment_code,
       count(DISTINCT t.task_id) AS polluted_again
FROM cleanup_task t
JOIN coastal_segment s ON s.segment_id = t.segment_id
JOIN litter_report r ON r.segment_id = t.segment_id
WHERE r.status <> 'rejected'
  AND r.reported_at > t.completed_at
  AND r.reported_at < t.completed_at + interval '60 days'
GROUP BY s.segment_code
ORDER BY polluted_again DESC, s.segment_code
LIMIT 5;

-- Q6. Verified reports that still wait for a cleanup task
SELECT r.report_id, s.segment_code, r.litter_type,
       r.verified_at::date AS verified_on
FROM litter_report r
JOIN coastal_segment s ON s.segment_id = r.segment_id
WHERE r.status = 'verified'
ORDER BY r.verified_at
LIMIT 5;

-- Q7. The 5 users with the most reward points
SELECT u.nickname, u.role, sum(w.points) AS total_points
FROM reward w
JOIN app_user u ON u.user_id = w.user_id
GROUP BY u.nickname, u.role
ORDER BY total_points DESC, u.nickname
LIMIT 5;
