-- Optional reference schema (tables are created by SQLAlchemy on startup)

CREATE TABLE IF NOT EXISTS attempts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT NOT NULL,
  slug TEXT NOT NULL,
  title TEXT,
  difficulty TEXT,
  language TEXT NOT NULL,
  model TEXT NOT NULL,
  prompt_tokens INTEGER,
  completion_tokens INTEGER,
  total_tokens INTEGER,
  status TEXT NOT NULL,
  error TEXT,
  solution_code TEXT,
  explanation_md TEXT,
  tests TEXT,
  test_output TEXT
);
