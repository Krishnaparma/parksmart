# 🅿️ ParkSmart — Parking Booking Marketplace

A production-style two-sided marketplace where customers can find, book, and pay for parking
nearby, and parking owners can list and manage their lots. Built with **Python + Flask** and
backed by custom **Data Structures & Algorithms** for search, ranking, geo, and waitlists.

## ✨ Features

### For Customers
- 🔐 Login & registration
- 🔍 Smart search (area, city, min slots, max price, vehicle type)
- 📍 "Parking near me" via GPS coordinates (haversine)
- 🧠 Trie-powered autocomplete on area/city names
- 💳 Pay via UPI / Card / Wallet / NetBanking (mock gateway)
- 🧾 Instant digital receipt (printable as PDF)
- ⏳ Auto waitlist when a lot is full
- ❌ Cancel booking + refund info

### For Parking Owners
- 🔐 Separate owner login & dashboard
- ➕ Add new parking lots (name, address, lat/lon, slots, price, amenities)
- 📝 Edit lot capacity & price
- 📊 See total slots / booked / utilization stats
- 👀 Public listing visibility to all customers

## 🧠 DSA Used

| Structure | Use |
|---|---|
| **HashMap** (separate chaining) | O(1) lookup for users by email and lots by id |
| **BST** (Binary Search Tree) | Range queries on price (`search_by_price_range`) and min slots (`search_by_min_slots`) |
| **Trie** (prefix tree) | Autocomplete on area/city names |
| **Graph** + **Dijkstra** | "Other lots nearby" — edges are haversine distances |
| **MinHeap** | Cheap available lots first |
| **Queue** | Per-lot waitlist (FIFO) |
| **Stack** | Undo last booking action |
| **Haversine formula** | Distance from GPS coords for "near me" |

## 🗂 Project Layout

```
parking_app/
├── app.py                  # Flask entry + home + search routes
├── auth.py                 # /auth/login, /auth/register, require_login decorator
├── parking_routes.py       # /parking/ browse, detail, nearby, autocomplete
├── booking_routes.py       # /booking/ book, receipt, my bookings, cancel
├── owner_routes.py         # /owner/ dashboard, add lot, edit lot
├── data_store.py           # In-memory datastore backed by DSA + demo data
├── dsa_structures.py       # HashMap, BST, Trie, Graph, MinHeap, Queue, Stack
├── utils/
│   ├── payment.py          # Mock payment processor (UPI/Card/Wallet/NetBanking)
│   └── receipt.py          # Printable HTML receipt
├── requirements.txt
├── static/css/app.css
└── templates/
    ├── base.html, home.html, 404.html, 500.html
    ├── auth/{login,register}.html
    ├── parking/{browse,detail,nearby}.html
    ├── booking/{book,receipt,my_bookings}.html
    └── owner/{dashboard,add_lot,edit_lot}.html
```

## 🚀 Run locally

```bash
cd parking_app
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000

### Demo credentials
- **Customer** — `aarav@example.com` / `demo123`
- **Owner**    — `priya@example.com` / `demo123`

The seed data adds 6 demo parking lots across Delhi / Bengaluru / Mumbai / Kolkata / Chennai.

## 🛣 Production hardening checklist

Before going to market:
1. Replace in-memory `DataStore` with PostgreSQL + SQLAlchemy.
2. Replace mock `process_payment` with Razorpay/Stripe SDK calls.
3. Use Werkzeug `generate_password_hash` for passwords.
4. Add CSRF protection (`flask-wtf`).
5. Add email / SMS receipts (SendGrid / Twilio).
6. Add real maps widget (Leaflet / Google Maps) for live "near me".
7. Containerize (Docker) and deploy behind gunicorn + nginx.
8. Add rate-limiting + audit logs.
