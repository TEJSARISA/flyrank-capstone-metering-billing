# Evidence
`python -m pytest -q` proves: duplicate idempotency key creates one event; 100 input + 100 cached + 50 output + 50 reasoning costs 1,100 micro-cents; exact limit allows one request and next returns 429; invalid webhook signature returns 400; replay is ignored; verified checkout webhook changes Free to Pro.
