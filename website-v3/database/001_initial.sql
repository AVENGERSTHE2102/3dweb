BEGIN;
CREATE TABLE IF NOT EXISTS sales_users(id uuid PRIMARY KEY,email text UNIQUE NOT NULL,role text NOT NULL CHECK(role IN ('administrator','manager','representative')),active boolean NOT NULL DEFAULT true);
CREATE TABLE IF NOT EXISTS leads(id uuid PRIMARY KEY,name text NOT NULL,mobile text UNIQUE NOT NULL,email text,stage text NOT NULL DEFAULT 'New',assigned_to uuid REFERENCES sales_users(id),created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS enquiries(id uuid PRIMARY KEY,lead_id uuid NOT NULL REFERENCES leads(id),request_id uuid UNIQUE NOT NULL,digest text NOT NULL,interest text NOT NULL,source text NOT NULL,attribution jsonb NOT NULL DEFAULT '{}',office_id text,floor_id text,created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS consent_records(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,enquiry_id uuid NOT NULL REFERENCES enquiries(id),version text NOT NULL,created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS activities(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,lead_id uuid REFERENCES leads(id),user_id uuid REFERENCES sales_users(id),note text NOT NULL,created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS site_visits(id uuid PRIMARY KEY,lead_id uuid REFERENCES leads(id),requested_at timestamptz,confirmed_at timestamptz,completed_at timestamptz);
CREATE TABLE IF NOT EXISTS follow_ups(id uuid PRIMARY KEY,lead_id uuid REFERENCES leads(id),user_id uuid REFERENCES sales_users(id),due_at timestamptz NOT NULL,completed_at timestamptz);
CREATE TABLE IF NOT EXISTS notification_jobs(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,enquiry_id uuid UNIQUE REFERENCES enquiries(id),attempts int NOT NULL DEFAULT 0,due_at timestamptz NOT NULL DEFAULT now(),delivered_at timestamptz);
CREATE TABLE IF NOT EXISTS audit_logs(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,user_id uuid REFERENCES sales_users(id),action text NOT NULL,subject_id uuid,created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS rate_limits(bucket text PRIMARY KEY,count int NOT NULL,expires timestamptz NOT NULL);
CREATE INDEX IF NOT EXISTS lead_stage ON leads(stage,created_at);
CREATE INDEX IF NOT EXISTS enquiry_lead ON enquiries(lead_id,created_at);
CREATE INDEX IF NOT EXISTS jobs_due ON notification_jobs(due_at) WHERE delivered_at IS NULL;
COMMIT;

