BEGIN;
CREATE TABLE IF NOT EXISTS users (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  email text UNIQUE NOT NULL CHECK (email = lower(trim(email)) AND email <> ''),
  name text NOT NULL CHECK (trim(name) <> ''),
  password text NOT NULL,
  picture text NOT NULL DEFAULT '',
  "createdAt" timestamptz NOT NULL DEFAULT now(),
  "lastLogin" timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS resumes (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  "userId" uuid NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
  "fileName" text NOT NULL,
  "extractedText" text NOT NULL,
  "updatedAt" timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS interviews (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  "userId" uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  role text NOT NULL,
  "resumeText" text NOT NULL,
  status text NOT NULL CHECK (status IN ('in_progress', 'completed')),
  "totalQuestions" integer NOT NULL,
  "currentQuestion" integer NOT NULL CHECK ("currentQuestion" BETWEEN 1 AND "totalQuestions"),
  questions jsonb NOT NULL,
  messages jsonb NOT NULL,
  "codeSubmissions" jsonb NOT NULL DEFAULT '[]',
  "lastAudio" text NOT NULL DEFAULT '',
  feedback jsonb,
  "overallScore" double precision,
  revision integer NOT NULL DEFAULT 0,
  "createdAt" timestamptz NOT NULL DEFAULT now(),
  "updatedAt" timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS interviews_user_history
  ON interviews ("userId", "createdAt" DESC, id DESC);
COMMIT;
