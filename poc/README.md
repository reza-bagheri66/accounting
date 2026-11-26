# Journal Core PoC

This directory is an isolated, test-only proof harness. It is not the production Accounting application and must never be deployed with real financial data.

## Scope of this first commit

- Pin a reproducible PoC toolchain: Python 3.13, Django 5.2.19, Psycopg 3.3.9, PostgreSQL 18.7.
- Enforce PostgreSQL-only settings; SQLite is deliberately rejected.
- Implement the test-profile amount/line validation contract in a pure domain module.
- Run the domain contract and a real PostgreSQL connectivity/version test in CI.

The toolchain is a reversible PoC choice, not a production stack decision. Django 5.2 is selected because it is an LTS series with extended support through April 2028; PostgreSQL 18.7 is used as the mature supported target while PostgreSQL 19.0 has only just been released and Psycopg's published compatibility table currently lists PostgreSQL through 18. The production persistence/deployment choice remains open.

## Run locally

From this directory:

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
docker compose up -d db
set -a && . ./.env && set +a
python manage.py check
python manage.py test
```

The example credentials and secret are test-only. Never reuse them outside this disposable PoC.

## Current boundary

No persistent Journal/JournalLine schema, production chart, tax policy, revenue recognition, FX, provider integration, production authentication, installer, or offline multi-writer behavior is implemented here. The next slice adds the minimal persistence model, transaction service, PostgreSQL constraints/triggers, and adversarial tests. Passing this harness is not production approval.
