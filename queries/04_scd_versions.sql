WITH top AS (
  SELECT person_id
  FROM dim_person
  GROUP BY person_id
  ORDER BY COUNT(*) DESC, person_id
  LIMIT 1
)
SELECT *
FROM dim_person
WHERE person_id IN (SELECT person_id FROM top)
ORDER BY valid_from;