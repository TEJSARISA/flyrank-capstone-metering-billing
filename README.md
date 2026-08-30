# Usage Metering & Billing Engine
FastAPI billing backend with exactly-once metering, quota checks, integer money math, Stripe test-mode checkout and signed webhook sync.
```text
Client -> /generate + Idempotency-Key -> quota check -> usage event -> usage rollup
Stripe test checkout -> signed /webhooks/stripe -> dedupe -> plan/status mirror
```
## Run
`cp .env.example .env && pip install -r requirements.txt && python -m app.seed && uvicorn app.main:app --port 8002`

Run tests: `python -m pytest -q`.

Free: 1,000 API calls / 100,000 tokens monthly. Pro: 10,000 / 1,000,000. All money is integer micro-cents. Pinned token price: input=2, cached input=1, output=8, reasoning=8 micro-cents/token; reasoning uses output price.

## Stripe test mode
Create a recurring Pro price in Stripe test mode, then set `STRIPE_SECRET_KEY`, `STRIPE_PRO_PRICE_ID`, and the signing secret emitted by `stripe listen --forward-to localhost:8002/webhooks/stripe` in `.env`. `POST /checkout/tenant-a` returns the real Stripe test Checkout URL; use card `4242 4242 4242 4242`. Stripe then posts a signature-verified event, which upgrades the tenant. Replay it with `stripe trigger checkout.session.completed`; duplicate IDs are ignored.

## Limitations
No live Stripe key is accepted - only `sk_test_` credentials. SQLite and in-process service suit this demo, not multi-instance production.
