# Design
Tenants reference plans; usage events use a unique `(tenant_id, idem_key)` constraint for exactly once behavior. Subscription and webhook event tables mirror verified Stripe truth and deduplicate replays. HTTP is in `main.py`, money/quota logic in `services.py`, and migrations in `db.py`. Non-goal: real money or invoicing; test mode only.
