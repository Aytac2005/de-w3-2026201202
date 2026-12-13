CREATE INDEX idx_dim_person_pid ON dim_person(person_id);
CREATE INDEX idx_fact_person ON fact_event(person_key);