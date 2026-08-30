import os,sqlite3
from pathlib import Path
def connect():
 p=os.getenv('DATABASE_PATH','./data/billing.db');Path(p).parent.mkdir(parents=True,exist_ok=True);d=sqlite3.connect(p);d.row_factory=sqlite3.Row;return d
def migrate():
 with connect() as d:d.executescript('''CREATE TABLE IF NOT EXISTS plans(id TEXT PRIMARY KEY,api_limit INTEGER,tokens_limit INTEGER,api_price_cents INTEGER);CREATE TABLE IF NOT EXISTS tenants(id TEXT PRIMARY KEY,name TEXT,plan_id TEXT REFERENCES plans(id),status TEXT);CREATE TABLE IF NOT EXISTS subscriptions(id TEXT PRIMARY KEY,tenant_id TEXT,provider_subscription_id TEXT UNIQUE,status TEXT,plan_id TEXT);CREATE TABLE IF NOT EXISTS usage_events(id TEXT PRIMARY KEY,tenant_id TEXT,kind TEXT,quantity INTEGER,idem_key TEXT, input_tokens INTEGER DEFAULT 0,cached_input_tokens INTEGER DEFAULT 0,output_tokens INTEGER DEFAULT 0,reasoning_tokens INTEGER DEFAULT 0,created_at TEXT DEFAULT CURRENT_TIMESTAMP,UNIQUE(tenant_id,idem_key));CREATE TABLE IF NOT EXISTS webhook_events(id TEXT PRIMARY KEY,processed_at TEXT DEFAULT CURRENT_TIMESTAMP);CREATE INDEX IF NOT EXISTS idx_usage_tenant ON usage_events(tenant_id,kind);''')
