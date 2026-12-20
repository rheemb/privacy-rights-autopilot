-- Postgres / Supabase schema generated from the SQLAlchemy models.
-- Apply in the Supabase SQL editor or via `supabase db push`.

CREATE TABLE events (
	id SERIAL NOT NULL, 
	lookup_id VARCHAR(36) NOT NULL, 
	agent VARCHAR(64) NOT NULL, 
	status VARCHAR(32) NOT NULL, 
	message TEXT, 
	ts TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id)
);
CREATE INDEX ix_events_lookup_id ON events (lookup_id);

CREATE TABLE fallback_usage (
	id SERIAL NOT NULL, 
	provider VARCHAR(32) NOT NULL, 
	day VARCHAR(10) NOT NULL, 
	month VARCHAR(7) NOT NULL, 
	requests INTEGER NOT NULL, 
	units INTEGER NOT NULL, 
	PRIMARY KEY (id)
);
CREATE INDEX ix_fallback_usage_day ON fallback_usage (day);
CREATE INDEX ix_fallback_usage_month ON fallback_usage (month);
CREATE INDEX ix_fallback_usage_provider ON fallback_usage (provider);

CREATE TABLE lookups (
	id VARCHAR(36) NOT NULL, 
	domain VARCHAR(255) NOT NULL, 
	request_types JSON NOT NULL, 
	jurisdiction VARCHAR(32) NOT NULL, 
	status VARCHAR(32) NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	finished_at TIMESTAMP WITH TIME ZONE, 
	result JSON, 
	PRIMARY KEY (id)
);
CREATE INDEX ix_lookups_domain ON lookups (domain);

CREATE TABLE registry_brokers (
	id SERIAL NOT NULL, 
	broker_id VARCHAR(64) NOT NULL, 
	year INTEGER NOT NULL, 
	name VARCHAR(512) NOT NULL, 
	dba VARCHAR(512), 
	website TEXT, 
	website_domain TEXT, 
	email VARCHAR(320), 
	phone VARCHAR(64), 
	address TEXT, 
	city VARCHAR(128), 
	state VARCHAR(64), 
	zip_code VARCHAR(32), 
	country VARCHAR(64), 
	rights_url TEXT, 
	rights_domain VARCHAR(255), 
	rights_url_bare BOOLEAN NOT NULL, 
	rights_is_homepage BOOLEAN NOT NULL, 
	email_domain_mismatch BOOLEAN NOT NULL, 
	collects_minors BOOLEAN NOT NULL, 
	collects_logins BOOLEAN NOT NULL, 
	collects_gov_id BOOLEAN NOT NULL, 
	collects_citizenship BOOLEAN NOT NULL, 
	collects_union BOOLEAN NOT NULL, 
	collects_sexual_orientation BOOLEAN NOT NULL, 
	collects_gender_identity BOOLEAN NOT NULL, 
	collects_biometric BOOLEAN NOT NULL, 
	collects_geolocation BOOLEAN NOT NULL, 
	collects_reproductive_health BOOLEAN NOT NULL, 
	sold_foreign_actor BOOLEAN NOT NULL, 
	sold_federal_gov BOOLEAN NOT NULL, 
	sold_state_govs BOOLEAN NOT NULL, 
	sold_law_enforcement BOOLEAN NOT NULL, 
	sold_genai BOOLEAN NOT NULL, 
	regulated_fcra BOOLEAN NOT NULL, 
	regulated_glba BOOLEAN NOT NULL, 
	regulated_iippa BOOLEAN NOT NULL, 
	regulated_cmia BOOLEAN NOT NULL, 
	regulated_hipaa BOOLEAN NOT NULL, 
	source_url TEXT, 
	retrieved_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_registry_broker_year UNIQUE (broker_id, year)
);
CREATE INDEX ix_registry_brokers_website_domain ON registry_brokers (website_domain);
CREATE INDEX ix_registry_brokers_year ON registry_brokers (year);
CREATE INDEX ix_registry_brokers_rights_domain ON registry_brokers (rights_domain);
CREATE INDEX ix_registry_brokers_broker_id ON registry_brokers (broker_id);

CREATE TABLE registry_link_checks (
	id SERIAL NOT NULL, 
	broker_id VARCHAR(64) NOT NULL, 
	year INTEGER NOT NULL, 
	kind VARCHAR(16) NOT NULL, 
	url TEXT, 
	http_status INTEGER, 
	final_url TEXT, 
	redirected BOOLEAN NOT NULL, 
	content_type VARCHAR(128), 
	language_found BOOLEAN NOT NULL, 
	is_homepage BOOLEAN NOT NULL, 
	snippet TEXT, 
	content_hash VARCHAR(64), 
	checked_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	error TEXT, 
	PRIMARY KEY (id)
);
CREATE INDEX ix_registry_link_checks_year ON registry_link_checks (year);
CREATE INDEX ix_registry_link_checks_broker_id ON registry_link_checks (broker_id);

CREATE TABLE registry_metrics (
	id SERIAL NOT NULL, 
	broker_id VARCHAR(64) NOT NULL, 
	year INTEGER NOT NULL, 
	delete_total INTEGER, 
	delete_whole INTEGER, 
	delete_part INTEGER, 
	delete_denied INTEGER, 
	delete_median_days FLOAT, 
	optout_total INTEGER, 
	optout_whole INTEGER, 
	optout_denied INTEGER, 
	optout_median_days FLOAT, 
	fulfillment_rate FLOAT, 
	denial_rate FLOAT, 
	metrics_json JSON NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_registry_metric_year UNIQUE (broker_id, year)
);
CREATE INDEX ix_registry_metrics_broker_id ON registry_metrics (broker_id);
CREATE INDEX ix_registry_metrics_year ON registry_metrics (year);

CREATE TABLE requests (
	id SERIAL NOT NULL, 
	lookup_id VARCHAR(36), 
	session_id VARCHAR(64), 
	company VARCHAR(255) NOT NULL, 
	request_type VARCHAR(32) NOT NULL, 
	jurisdiction VARCHAR(32) NOT NULL, 
	sent_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	ack_due_at TIMESTAMP WITH TIME ZONE, 
	response_due_at TIMESTAMP WITH TIME ZONE, 
	optout_due_at TIMESTAMP WITH TIME ZONE, 
	extension_due_at TIMESTAMP WITH TIME ZONE, 
	status VARCHAR(32) NOT NULL, 
	notes TEXT, 
	PRIMARY KEY (id)
);
CREATE INDEX ix_requests_session_id ON requests (session_id);
CREATE INDEX ix_requests_lookup_id ON requests (lookup_id);
