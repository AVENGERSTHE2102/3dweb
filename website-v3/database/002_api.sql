CREATE OR REPLACE FUNCTION store_enquiry(payload jsonb,payload_digest text) RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path=public AS $$
DECLARE previous text; customer uuid; enquiry uuid:=gen_random_uuid();
BEGIN
PERFORM pg_advisory_xact_lock(hashtext(payload->>'requestId'));
SELECT digest INTO previous FROM enquiries WHERE request_id=(payload->>'requestId')::uuid;
IF FOUND THEN RETURN previous=payload_digest; END IF;
INSERT INTO leads(id,name,mobile,email) VALUES(gen_random_uuid(),payload->>'name',payload->>'mobile',nullif(payload->>'email',''))
ON CONFLICT(mobile) DO UPDATE SET name=excluded.name RETURNING id INTO customer;
INSERT INTO enquiries(id,lead_id,request_id,digest,interest,source,attribution,office_id,floor_id)
VALUES(enquiry,customer,(payload->>'requestId')::uuid,payload_digest,payload->>'interest',payload->>'source',payload->'attribution',nullif(payload->>'office',''),nullif(payload->>'floor',''));
INSERT INTO consent_records(enquiry_id,version) VALUES(enquiry,'contact-2026-12');
INSERT INTO notification_jobs(enquiry_id) VALUES(enquiry);
RETURN true;
END; $$;
CREATE OR REPLACE FUNCTION allow_enquiry(key_hash text) RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path=public AS $$
DECLARE amount int;
BEGIN
DELETE FROM rate_limits WHERE expires<now();
INSERT INTO rate_limits(bucket,count,expires) VALUES(key_hash,1,now()+interval '10 minutes')
ON CONFLICT(bucket) DO UPDATE SET count=rate_limits.count+1 RETURNING count INTO amount;
RETURN amount<=12;
END; $$;
REVOKE ALL ON FUNCTION store_enquiry(jsonb,text),allow_enquiry(text) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION store_enquiry(jsonb,text),allow_enquiry(text) TO service_role;
DO $$ DECLARE t text; BEGIN FOREACH t IN ARRAY ARRAY['leads','enquiries','sales_users','consent_records','activities','site_visits','follow_ups','notification_jobs','audit_logs','rate_limits'] LOOP EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY',t); END LOOP; END $$;
