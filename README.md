# mc-catalog

Owns sports, leagues, teams, fixtures, standings and the read views of them. Serves the website and the CYD boards.
Does not scrape (that is `mc-ingest`) and never reads another service's schema.

## Layout

```
app/
  main.py              creates the app, mounts routers under /v1
  config.py            environment variables (DATABASE_URL, REDIS_URL)
  api/                 HTTP only: routes and response schemas, no rules, no SQL
    schemas/           response models
  domain/              the rules (ordering, featured match, head to head ...), no HTTP, no SQL
  db/
    models/            one file per concern: sport, league, team, fixture, standing, messaging
    repositories/      every query lives here
    migrations/        Alembic (alembic.ini is in app/db/)
    seed/              reference data (sports and leagues), safe to repeat
  crests/              crest download, crop and storage (store.py is the only code touching the image bytes)
  cache/               Redis cache keyed by data version
  events/              outbox (publishing) and consumers (applying ingest.records)
tests/                 mirrors app/
```

## Run

Locally through `mc-platform` (`docker compose -f compose.dev.yml up`). Tests need no database:

```
pip install -r requirements-dev.txt
pytest
```

Database changes: edit a model in `app/db/models/`, then generate a migration and read it before committing:

```
alembic -c app/db/alembic.ini revision --autogenerate -m "what changed"
alembic -c app/db/alembic.ini upgrade head
python -m app.db.seed.reference_data
```
