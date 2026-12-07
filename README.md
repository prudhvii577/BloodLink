# BloodLink — structured edition with hospital blood exchange

See `EXCHANGE_GUIDE.md` for the new feature, setup, upgrade instructions, and a complete hospital-to-hospital demonstration. See `PROJECT_GUIDE.md` for a folder-by-folder explanation and a map from each website option to its frontend and backend files. This edition separates pages, components, styles, services, models, serializers and API views. The duplicate View request link on the details page is fixed.

A local educational full-stack project: React + Vite, Django REST Framework, JWT and SQLite. Includes a public request board, donor account, compatibility chart, hospital request desk and analytics dashboard.

## Requirements
- Python 3.11–3.13 and pip
- Node.js 20 or 22 and npm
- Internet connection to install dependencies once

## Start on Windows (PowerShell)

Extract the ZIP, open the `BloodLink` folder in VS Code, then open two terminals.

Terminal 1 (backend):

```powershell
cd backend
python -m venv env
.\env\Scripts\python.exe -m pip install -r requirements.txt
.\env\Scripts\python.exe manage.py migrate
.\env\Scripts\python.exe manage.py seed_requests
.\env\Scripts\python.exe manage.py runserver 8000
```

Terminal 2 (frontend), from the BloodLink folder:

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:3000. Keep both terminals running. No need to activate the virtual environment when using the explicit interpreter as above.

## Keep your existing registered accounts and data

If you already used the original BloodLink project, you can keep that database. Stop the old Django server and copy the old `backend/db.sqlite3` into the new `BloodLink/backend/` directory. Back up the original file first. Run `python manage.py migrate` in the new backend environment, then **skip `seed_requests`**. The Django app label and original migration file are unchanged; migration 0002 adds the inventory and transfer tables. To add missing fictional stock for existing sample hospitals, optionally run `python manage.py seed_inventory`. Do not overwrite the old project or copy its virtual environment. For a fresh demo database, follow the original setup steps including `seed_requests`.

## Start on macOS/Linux

```bash
cd backend
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_requests
python manage.py runserver 8000
```

In a second terminal, from BloodLink:

```bash
cd frontend
npm install
npm run dev
```

The provided frontend `.env` configures `VITE_API_BASE_URL=http://localhost:8000`. If missing, copy `.env.example` to `.env`. Restart Vite after changing it. API requests use the centralized `src/services/api.js` client. The API is at http://localhost:8000/api/requests/.

## Demo accounts

All use `secret123` (local demonstration only).

| Username | Role | Details |
|---|---|---|
| Ananya | Donor | O-, Hyderabad, eligible under the demo interval |
| Rahul | Donor | B+, Hyderabad, 60 days until eligible |
| Meera | Hospital | Sunrise General Hospital, 14 requests |
| Aditi | Donor | O+, Hyderabad, never donated |
| Arjun | Hospital | Lotus Medical Centre |

The seed creates 54 requests, including six critical entries, 12 donors and 5 hospitals. **The seed command resets all existing requests, pledges, hospital stock/transfers belonging to demo accounts and non-superuser accounts**; use it only on the demonstration database. Dates are relative to the seed run. To preview Rahul's eligibility in request 7's donor list, select a date 60 days after seeding. To inspect the admin, run `python manage.py createsuperuser` using the backend environment, then open http://localhost:8000/admin/.

## Verification

After installing dependencies:

```bash
# Backend, in its virtual environment
python manage.py check
python manage.py test
# Frontend, in frontend directory
npm run build
```

`core/tests.py` contains API integration tests covering registration, filtering, critical-tier access, eligibility boundaries, role ownership, pledge transitions and dashboard defaults.

The original structured edition was statically checked. For the upgraded build, Django checks, migration application, schema consistency, all 14 automated backend tests, and the React production build passed. The original static checks included: the original backend models, serializers and views have matching abstract syntax trees after separation; all 33 JavaScript/JSX modules parse and local imports resolve; all 170 CSS rules remain unchanged in the original order; URL encoding and decimal display checks pass. The duplicate request link remains hidden on the detail page. See TEST_RESULTS.md for upgraded verification results.

## Design decisions and limitations

- This is a standalone implementation from the supplied description; no starter project or original seed database was supplied. The API follows the described fields and routes; unspecified dashboard keys and sample records were implemented locally. Sample names, contact details, illustrations and credentials are fictional demo data.
- The 90-day interval and universal red-cell compatibility table are implemented as the requested **educational rules**, not clinical guidance. Different blood components require different compatibility rules, and actual donation eligibility requires professional screening. Do not use this project for real patient care or emergency coordination.
- `last_donation` is stored; eligibility is derived. The server checks roles and critical visibility, and records donations in a transaction. Pledge records retain copied request details when a request is deleted.
- Hospital accounts are self-registered for the local exercise. Before any deployment, require verified hospital accounts, secure secrets, HTTPS, stronger token handling, privacy controls, appropriate audit logging, consent, database backups, and professional clinical validation. Never deploy with demo credentials or development settings.
