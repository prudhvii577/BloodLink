# Verification results — BloodLink hospital exchange

The following checks were completed with Python 3.12, Django 5.2, DRF 3.16, React 18 and Vite 6, using a disposable SQLite database.

| Test | Result |
|---|---|
| Django system check | PASS — no issues |
| Migration application on a new database | PASS |
| Migration consistency (makemigrations --check --dry-run) | PASS — no changes needed |
| Upgrade from original migration 0001 with existing hospital, donor and request records | PASS — old accounts and requests preserved |
| Original donor-workflow automated tests | PASS — 6/6 |
| New hospital-exchange automated tests | PASS — 8/8 |
| React production build | PASS |
| Full end-to-end headless Chromium browser workflow | PASS |

The end-to-end test logged in as Arjun, searched for B+ Whole Blood in Hyderabad, sent a request for 3 units from Meera, approved it as Meera, checked inventory reservation, dispatched, confirmed receipt as Arjun, checked completed history, and verified final quantities (Meera 7, Arjun 5). It also verified the Ananya donor view and absence of the redundant View request link. No uncaught page errors were observed.

## Run the automated backend tests

From the backend directory, with its virtual environment active:

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

From frontend:

```sh
npm run build
```

## Optional browser smoke test

The file `frontend/tests/exchange_smoke.py` documents and repeats the tested workflow.
It is not required to run the site. This test creates and completes a transfer; run it ONLY against a freshly seeded disposable demo database (never your existing data). If using a separate test environment, install Playwright and Chromium there, start the backend on 127.0.0.1:8000 and frontend with `npm run dev -- --host 127.0.0.1`, then run:

```sh
python -m pip install playwright
python -m playwright install chromium
python frontend/tests/exchange_smoke.py
```

Run the final command from the project root. The included ZIP contains the application sources, migrations, package lock, and tests, not the test database, virtual environment or installed dependency directories.
