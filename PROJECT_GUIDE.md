# BloodLink — code walkthrough

The original donor-workflow structure is described below. For the new hospital blood exchange feature (inventory, search, and transfers), read `EXCHANGE_GUIDE.md`.

BloodLink was reorganized to make it easier to study and explain. The frontend, API paths, SQLite schema, seed command and demo workflows remain compatible with the original project. The duplicated **View request** link on the detail screen is removed.

## Folder structure

```text
BloodLink/
├── README.md                 Setup, demo accounts and validation
├── PROJECT_GUIDE.md          How the code is organized
├── backend/
│   ├── manage.py             Django command-line entry point
│   ├── requirements.txt      Python dependencies
│   ├── bloodlink/
│   │   ├── settings.py       Database, JWT, CORS, installed apps
│   │   └── urls.py           Root URL configuration
│   └── core/
│       ├── constants.py      Compatibility table and 90-day interval
│       ├── urls.py           API endpoint-to-view mapping
│       ├── models/
│       │   ├── user.py       Donor/hospital accounts and eligibility
│       │   ├── blood_request.py  Blood request model and pledge totals
│       │   └── pledge.py     Donation promises and historical snapshots
│       ├── serializers/
│       │   ├── accounts.py   Registration validation and profile JSON
│       │   ├── blood_requests.py  Request validation and JSON fields
│       │   └── pledges.py    Pledge JSON
│       ├── views/
│       │   ├── accounts.py   Register, profile, logout
│       │   ├── public_requests.py  Board filters and compatibility API
│       │   ├── hospital_requests.py  Request CRUD, matching and lifecycle
│       │   ├── donor_pledges.py  Create, view and withdraw pledges
│       │   ├── donations.py  Record a donation in one transaction
│       │   ├── dashboard.py  Hospital analytics
│       │   └── helpers.py    Permission and pagination helpers
│       ├── migrations/       SQLite schema history (unchanged)
│       ├── management/commands/seed_requests.py  Demo data
│       ├── admin.py          Django admin registration
│       └── tests.py          Automated API tests
└── frontend/
    ├── package.json          JavaScript dependencies and scripts
    ├── .env                 API server address
    └── src/
        ├── main.jsx          React startup only
        ├── App.jsx           Maps browser URLs to pages
        ├── pages/
        │   ├── public/       RequestBoard, RequestDetail, Compatibility, NotFound
        │   ├── auth/         Login and Register
        │   ├── donor/        MyPledges and DonationHistory
        │   ├── account/      Profile
        │   └── hospital/     Dashboard, HospitalRequests, NewRequest, RequestDesk
        ├── components/
        │   ├── layout/       Header, navigation and footer
        │   ├── common/       Choice, Status, PageHead, loading/error/empty states
        │   ├── requests/     Hero, RequestCard, CriticalRequests, RequestFilters
        │   ├── auth/         Shared login and registration form
        │   ├── donor/        EligibilityBanner and PledgeTable
        │   └── hospital/     RequestForm
        ├── context/          AuthContext (shared user profile)
        ├── routes/           ProtectedRoute (role-based screen access)
        ├── hooks/            useLoad (fetch, loading, errors, retry)
        ├── services/         api.js (single API client and token helpers)
        ├── utils/            format.js (dates, units, encoded query strings)
        └── styles/           Separate CSS by screen/component; index.css imports them
```

## Where to find each website option

| Screen or action | React file | Django file |
|---|---|---|
| Login / register | `components/auth/AuthForm.jsx` | `views/accounts.py` (login uses Simple JWT) |
| Request board | `pages/public/RequestBoard.jsx` | `views/public_requests.py` |
| Filter controls | `components/requests/RequestFilters.jsx` | `views/public_requests.py` |
| Request card | `components/requests/RequestCard.jsx` | `serializers/blood_requests.py` |
| View request / I can give | `pages/public/RequestDetail.jsx` | `views/public_requests.py`, `views/donor_pledges.py` |
| Critical requests | `components/requests/CriticalRequests.jsx` | `views/public_requests.py`, `views/helpers.py` |
| Eligibility | `components/donor/EligibilityBanner.jsx` | `models/user.py` |
| Compatibility chart | `pages/public/Compatibility.jsx` | `constants.py`, `views/public_requests.py` |
| My pledges / History | `components/donor/PledgeTable.jsx` | `views/donor_pledges.py` |
| Profile | `pages/account/Profile.jsx` | `views/accounts.py` |
| Hospital dashboard | `pages/hospital/Dashboard.jsx` | `views/dashboard.py` |
| My requests | `pages/hospital/HospitalRequests.jsx` | `views/hospital_requests.py` |
| Create/edit request | `components/hospital/RequestForm.jsx` | `views/hospital_requests.py` |
| Matching donors | `pages/hospital/RequestDesk.jsx` | `views/hospital_requests.py` |
| Donation recorded | `pages/hospital/RequestDesk.jsx` | `views/donations.py` |

Frontend paths above are relative to `frontend/src`; backend paths are relative to `backend/core`.

## Follow one request through the application

1. Open `App.jsx` and find `/requests/:id`. It loads `RequestDetail.jsx`.
2. `RequestDetail.jsx` uses `useLoad` and `apiFetch` to get `/api/requests/7/`.
3. Django `core/urls.py` maps that address to `request_detail` in `views/public_requests.py`.
4. The view checks visibility, reads the BloodRequest model and serializes the data into JSON.
5. React passes that data to `RequestCard` and renders the detail view.
6. Press **I can give**. React sends POST `/api/pledges/`. Django checks role, eligibility, compatibility and request status before saving a Pledge in SQLite.
7. The hospital presses **Donation recorded**. `views/donations.py` saves the pledge status, request status and donor's last donation date in one transaction.

## Study order

Start with `App.jsx`, `RequestBoard.jsx`, and `RequestCard.jsx`. Next read `services/api.js`, `hooks/useLoad.js`, `core/urls.py`, and `views/public_requests.py`. Then explore the three models, serializers, authentication and pledge workflows. Finally read the hospital desk and dashboard.

## Important implementation boundaries

- React displays eligibility calculated by Django; no `is_eligible` database field exists.
- Only `api.js` makes browser fetch calls or reads/writes token cookies.
- Backend role permissions remain essential even when frontend routes are protected.
- The hospital exchange upgrade retains the original donor rules and adds migration 0002 for two new models. See the exchange guide for their code locations.
- This remains an educational demo, not a clinical decision system.
