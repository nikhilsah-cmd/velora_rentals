# VELORA — Vehicle Rental Demo

A full-stack starter project: HTML + CSS + JavaScript frontend, Python Flask backend, and SQLite database.

## Features
- Separate car and motorcycle categories.
- New and reused/pre-owned condition filters.
- Server-side filters: budget, manufacturing year, engine capacity, rating, minimum age, and model search.
- Sorting by price, model, year, and rating.
- Booking enquiry form saved to SQLite.
- Membership interest form (demo acknowledgement only).
- Responsive premium-style layout.

## Run locally

1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create and activate a virtual environment (recommended):

   Windows:
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

   macOS/Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Start the server:
   ```bash
   python app.py
   ```

6. Open the local address printed by Flask, usually http://127.0.0.1:5000

The SQLite database (`rentals.db`) is created automatically and demo vehicles are inserted on first run.

## Project structure

```text
velora_rentals/
├── app.py
├── requirements.txt
├── README.md
├── rentals.db          # generated automatically at runtime
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

## Important before real-world launch
This is a learning/demo foundation, not a production booking/payment platform. It does not yet implement user accounts, identity or driving-licence verification, live availability/overlap prevention, deposits, payment processing, cancellation/refund workflows, admin fleet management, email notifications, CSRF/rate-limit protections, or production deployment configuration. Add these before accepting real bookings or payments. Replace sample inventory, USD demo rates, age requirements and image links with verified local business information. Do not treat the sample prices, ratings, eligibility ages or availability as real offers.

## Images
Vehicle photography is loaded from Unsplash image URLs and is subject to the relevant image licence/terms. The image links are external, so an internet connection is needed to display them.
