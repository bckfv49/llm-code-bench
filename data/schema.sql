PRAGMA foreign_keys = ON;

CREATE TABLE cases (
    case_id TEXT PRIMARY KEY NOT NULL,
    task TEXT NOT NULL CHECK (task IN ('T1','T2','T3','T4','T5')),
    language TEXT NOT NULL,
    fingerprint TEXT NOT NULL UNIQUE,
    system_prompt TEXT NOT NULL,
    input_context TEXT NOT NULL,
    expected_output TEXT NOT NULL CHECK(json_valid(expected_output)),
    metadata TEXT NOT NULL CHECK(json_valid(metadata))
);

CREATE TABLE answers (
    case_id TEXT REFERENCES cases(case_id) NOT NULL,
    model TEXT NOT NULL,
    actual_model TEXT NOT NULL,
    raw_output TEXT NOT NULL CHECK(length(trim(raw_output)) > 0),
    passed INTEGER NOT NULL CHECK(passed IN (0,1)),
    latency_ms REAL NOT NULL CHECK(latency_ms >= 0),
    metrics TEXT NOT NULL CHECK(json_valid(metrics)),
    input_tokens INTEGER,
    output_tokens INTEGER,
    usd REAL,
    PRIMARY KEY (case_id, model)
);

CREATE VIEW scores AS
    SELECT model, task, count(*) AS answered, sum(passed) AS correct, avg(passed) AS accuracy,
           avg(latency_ms) AS mean_ms, sum(usd) AS known_usd
      FROM answers JOIN cases USING(case_id)
     GROUP BY model,task;
