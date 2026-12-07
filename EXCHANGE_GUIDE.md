# Hospital-to-hospital blood exchange

BloodLink now has two separate workflows:

- **Donor requests:** a hospital posts a request, an individual pledges, and the hospital records a donation. This original workflow is unchanged.
- **Hospital blood exchange:** a hospital searches for existing available stock at another hospital and requests a transfer.

## Run the updated project (Windows)

Open the extracted BloodLink folder in VS Code. Stop the previous project's servers first.

Terminal 1:

```powershell
cd backend
python -m venv env
env\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_requests
python manage.py runserver 8000
```

Terminal 2 (from the project root):

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:3000. Only seed a fresh demo database: `seed_requests` resets accounts, donor requests, pledges, stock and transfers.

### Upgrade without losing old accounts

1. Stop your old Django server and back up its `backend/db.sqlite3`.
2. Copy that file into the new project's `backend` directory before starting Django.
3. Create the new virtual environment and install the dependencies as above.
4. Run `python manage.py migrate`. Migration 0002 only adds the two new tables.
5. **Do not run seed_requests.** If you want sample stock for the existing demo hospitals, run `python manage.py seed_inventory` once; it adds missing stock records without overwriting existing ones. If you only use your own registered hospitals, add stock through the UI.
6. Run Django and React as above.

## Demonstration: Sunrise supplies Lotus

All demo accounts have password `secret123`.

1. Log in as **Meera** (Sunrise General Hospital). Open **Blood exchange → My inventory**. Initially B+ Whole Blood shows 10 units.
2. Log out and log in as **Arjun** (Lotus Medical Centre).
3. Open **Blood exchange → Find blood stock**. Filter group B+, component Whole Blood and city Hyderabad. Select Sunrise General Hospital and click **Request blood**.
4. Enter 3 units, then **Send transfer request**. View the pending request under outgoing requests.
5. Log out, sign in as Meera, open **Blood exchange → Transfer requests**, choose incoming requests, and click **Approve**.
6. Check Meera's inventory: 10 on hand, 3 reserved, 7 available. Approving does not yet move blood.
7. Return to the approved request and click **Mark dispatched** to simulate shipment. Sunrise now has 7 on hand, 0 reserved.
8. Log in as Arjun and open transfer requests. Click **Confirm receipt** only in the simulated workflow. The request becomes completed.
9. Check Arjun's inventory: 5 B+ Whole Blood units (the original 2 + the 3 received).
10. Filter transfers by Completed to see history.

The supplying hospital (the one holding the stock) approves, rejects and dispatches. The requesting hospital confirms receipt or cancels before dispatch. A cancelled approved request returns the reserved quantity to availability.

## Inventory explained

- On hand: physical quantity recorded in this simulated inventory.
- Reserved: the subset allocated to approved transfers but not yet dispatched.
- Available: on hand minus reserved.
- Pending requests do not reserve stock.
- Approving checks current availability again, so two requests cannot reserve the same units.
- Stock editing sets the exact total on hand and cannot reduce it below reserved stock.
- Dispatch removes the units from the supplier. Receipt adds them to the receiving hospital.
- All transfer status and stock updates run in an atomic database transaction. Duplicate or out-of-order actions are rejected.
- Existing donated/pledged units are not automatically imported into inventory. Hospitals record usable stock separately; transfers do not create donor history or automatically close individual patient requests.

## Code organization

| File | Responsibility |
| --- | --- |
| frontend/src/pages/hospital/exchange/Inventory.jsx | My inventory screen |
| frontend/src/pages/hospital/exchange/FindStock.jsx | Stock search and request screen |
| frontend/src/pages/hospital/exchange/Transfers.jsx | Incoming/outgoing requests and history |
| frontend/src/components/exchange/ExchangeNavigation.jsx | Shared navigation |
| frontend/src/components/exchange/StockForm.jsx | Add or update inventory |
| frontend/src/components/exchange/TransferRequestForm.jsx | Request units from a supplying hospital |
| frontend/src/components/exchange/TransferCard.jsx | Transfer details and allowed action buttons |
| frontend/src/services/exchangeApi.js | Exchange-specific API calls using the existing JWT client |
| frontend/src/styles/exchange.css | Blood exchange styles |
| backend/core/models/inventory.py | BloodStock table, quantities and DB constraints |
| backend/core/models/transfer.py | BloodTransfer table and statuses |
| backend/core/serializers/inventory.py | Stock validation and JSON response |
| backend/core/serializers/transfers.py | Request data validation and JSON response |
| backend/core/views/inventory.py | Own stock and search endpoints |
| backend/core/views/transfers.py | List/create requests and handle actions |
| backend/core/services/stock_transfers.py | Atomic stock adjustment and transition rules |
| backend/core/migrations/0002_blood_stock_and_transfer.py | Add new tables without changing old data |
| backend/core/management/commands/seed_inventory.py | Non-destructive fictional stock seeding |
| backend/core/test_transfers.py | Automated integration tests |

## API endpoints (authenticated hospital accounts only)

- GET /api/hospital/inventory/ — own inventory.
- POST /api/hospital/inventory/ — set stock for a blood group and component (fields: blood_group, component, units_on_hand).
- GET /api/hospital/stock-search/?blood_group=B%2B&component=Whole%20Blood — other hospitals' available stock; optional city filter.
- GET /api/hospital/transfers/?direction=incoming&status=pending — own requests only; direction and status are optional.
- POST /api/hospital/transfers/ — request (stock_id, units, optional reason).
- POST /api/hospital/transfers/{id}/{action}/ — approve, reject, dispatch, receive or cancel.

The application uses simulated aggregate quantities, not clinical blood-product tracking. Real-world use would require verified facilities, appropriate regulatory authorization, clinical screening, product lot/expiry and cold-chain tracking, staff permissions and audit records. No actual transfers or external communications occur in this project.
