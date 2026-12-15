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
    passed INTEGER CHECK(passed IN (0,1)),
    latency_ms REAL NOT NULL CHECK(latency_ms >= 0),
    metrics TEXT NOT NULL CHECK(json_valid(metrics)),
    input_tokens INTEGER,
    output_tokens INTEGER,
    usd REAL,
    PRIMARY KEY (case_id, model)
);

CREATE TABLE module_metrics (
    task TEXT NOT NULL,
    model TEXT NOT NULL,
    metrics TEXT NOT NULL CHECK(json_valid(metrics)),
    PRIMARY KEY(task,model)
);

CREATE VIEW scores AS
    SELECT a.model, c.task, count(*) AS answered, m.metrics,
           avg(a.latency_ms) AS mean_ms, sum(a.usd) AS known_usd
      FROM answers a JOIN cases c USING(case_id)
      JOIN module_metrics m ON m.task=c.task AND m.model=a.model
     GROUP BY a.model,c.task,m.metrics;
