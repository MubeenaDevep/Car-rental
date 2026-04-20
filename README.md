# 🚗 Car Rental Management System

A full-featured, production-ready **Car Rental Web Application** built with **Python (Flask)**, **SQLite**, and a modern responsive UI.

---

## ✨ Features

### 🔐 Authentication
- User Registration & Login (Admin + Customer roles)
- Secure password hashing (Werkzeug)
- Session management with Flask-Login
- Protected routes per role

### 🚗 Car Management (Admin)
- Add / Edit / Delete cars
- Upload car images
- Set per-day pricing
- Mark status: Available / Rented / Maintenance
- Filter & search cars

### 📅 Booking System (Customer)
- Browse & filter cars by type, fuel, transmission
- Real-time availability check (prevents double-booking)
- Dynamic cost calculator via AJAX
- Book with pick-up & return dates
- Date validation (no past dates, end > start)

### 💳 Payment Simulation
- Supports: Credit/Debit Card, UPI, Net Banking, Cash at Pickup
- Total amount calculated and displayed before confirming

### 📊 Dashboards
- **Admin:** Total cars, bookings, revenue, Chart.js revenue graph
- **Customer:** Active rentals, booking history, total spent

### 🧾 Booking Management
- Booking reference numbers (e.g. CR12345678)
- Status: Confirmed → Active → Completed / Cancelled
- Admin can update booking statuses
- Customer can cancel confirmed bookings

### 📄 PDF Invoice
- Download invoice for any booking (ReportLab)

### 🔍 Search & Filter
- Filter by car type, fuel, transmission
- Sort by price (asc/desc) or newest
- Text search by name or brand

### 🌙 Dark / Light Mode
- Toggle with one click
- Persisted in localStorage

### 📱 Responsive UI
- Mobile-friendly layout
- Sticky sidebar navigation
- Animated stat cards & car grid

---

## 🛠 Tech Stack

| Layer      | Technology                            |
|------------|---------------------------------------|
| Backend    | Python 3.10+, Flask 3.0               |
| Database   | SQLite (via Flask-SQLAlchemy)         |
| Auth       | Flask-Login, Werkzeug                 |
| Frontend   | HTML5, CSS3, Vanilla JS              |
| Charts     | Chart.js 4.4 (CDN)                   |
| Icons      | Font Awesome 6.5 (CDN)               |
| Fonts      | Google Fonts — Syne + DM Sans        |
| PDF        | ReportLab                            |
| Images     | Pillow (PIL)                         |

---

## ⚡ Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python app.py
```

### 3. Open in Browser
```
http://127.0.0.1:5000
```

> The SQLite database (`carrental.db`) is created automatically on first run.  
> 6 sample cars and 2 demo users are seeded automatically.

---

## 🔑 Default Login Credentials

| Role     | Email                    | Password      |
|----------|--------------------------|---------------|
| 👑 Admin    | admin@carrental.com   | admin123      |
| 👤 Customer | john@example.com      | customer123   |

---

## 📁 Project Structure

```
carrental/
├── app.py                      # App factory + seeder + entry point
├── requirements.txt
│
├── models/
│   ├── __init__.py
│   ├── database.py             # SQLAlchemy & LoginManager init
│   ├── user.py                 # User model (admin/customer)
│   ├── car.py                  # Car model + availability check
│   └── booking.py              # Booking model + ref generator
│
├── routes/
│   ├── __init__.py
│   ├── auth.py                 # /login  /register  /logout
│   ├── main.py                 # /  /cars  /car/<id>
│   ├── admin.py                # /admin/* (dashboard, cars, bookings, reports)
│   └── customer.py             # /customer/* (dashboard, book, my-bookings)
│
├── templates/
│   ├── base.html               # Shared layout, navbar, dark mode
│   ├── auth/
│   │   ├── login.html
│   │   └── register.html
│   ├── main/
│   │   ├── index.html          # Homepage with hero + featured cars
│   │   ├── browse.html         # Filter & search cars
│   │   └── car_detail.html     # Single car page
│   ├── admin/
│   │   ├── base_admin.html     # Admin sidebar layout
│   │   ├── dashboard.html      # Stats + Chart.js revenue graph
│   │   ├── cars.html           # Car list table
│   │   ├── car_form.html       # Add / Edit car form
│   │   ├── bookings.html       # All bookings + status update
│   │   ├── customers.html      # Customer list
│   │   └── reports.html        # Monthly revenue + car type charts
│   └── customer/
│       ├── dashboard.html      # Customer overview
│       ├── book_car.html       # Booking form + live cost calculator
│       ├── my_bookings.html    # Booking history with filter
│       └── booking_detail.html # Full booking info + invoice download
│
└── static/
    ├── css/
    │   └── style.css           # Extra animations & polish
    ├── js/
    │   └── app.js              # Global JS: theme, animations, UX
    └── images/
        └── cars/               # Uploaded + generated car images
```

---

## 🔒 Key Business Logic

### Double-Booking Prevention
```python
# models/car.py
def is_available_for_dates(self, start_date, end_date):
    conflicting = Booking.query.filter(
        Booking.car_id == self.id,
        Booking.status.in_(['confirmed', 'active']),
        Booking.start_date < end_date,   # overlap check
        Booking.end_date > start_date
    ).first()
    return conflicting is None
```

### Dynamic Cost Calculation (AJAX)
- `/customer/api/calculate-cost?car_id=&start=&end=`
- Returns `{ days, price_per_day, total, available }`
- Book button stays **disabled** until dates are valid and car is available

### Booking Reference
- Auto-generated: `CR` + 8 random digits (e.g. `CR47291043`)
- Unique constraint in DB

---

## 🌐 API Endpoints

| Method | URL                                     | Description                    |
|--------|-----------------------------------------|--------------------------------|
| GET    | `/`                                     | Homepage                       |
| GET    | `/cars`                                 | Browse + filter cars           |
| GET    | `/car/<id>`                             | Car detail page                |
| GET    | `/login`                                | Login page                     |
| POST   | `/login`                                | Authenticate user              |
| GET    | `/register`                             | Register page                  |
| POST   | `/register`                             | Create account                 |
| GET    | `/logout`                               | Logout                         |
| GET    | `/admin/dashboard`                      | Admin dashboard                |
| GET    | `/admin/cars`                           | Manage cars                    |
| GET/POST | `/admin/cars/add`                     | Add new car                    |
| GET/POST | `/admin/cars/edit/<id>`               | Edit car                       |
| POST   | `/admin/cars/delete/<id>`               | Delete car                     |
| GET    | `/admin/bookings`                       | All bookings                   |
| POST   | `/admin/bookings/update/<id>`           | Update booking status          |
| GET    | `/admin/customers`                      | Customer list                  |
| GET    | `/admin/reports`                        | Revenue reports                |
| GET    | `/customer/dashboard`                   | Customer dashboard             |
| GET/POST | `/customer/book/<car_id>`             | Book a car                     |
| GET    | `/customer/bookings`                    | My bookings                    |
| GET    | `/customer/booking/<id>`                | Booking detail                 |
| POST   | `/customer/booking/<id>/cancel`         | Cancel booking                 |
| GET    | `/customer/booking/<id>/invoice`        | Download PDF invoice           |
| GET    | `/customer/api/calculate-cost`          | AJAX cost + availability check |

---

## 🎨 UI Design

- **Typography:** Syne (headings) + DM Sans (body)
- **Color Palette:** Navy `#0f3460` primary, Crimson `#e94560` accent
- **Dark Mode:** Full CSS variable system, toggled and persisted
- **Animations:** Staggered card reveals, stat counters, button loading states
- **Mobile:** Responsive grid, collapsible sidebar

---

## 📦 Dependencies

```
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-Login==0.6.3
Flask-WTF==1.2.1
Werkzeug==3.0.1
WTForms==3.1.1
Pillow==10.1.0
reportlab==4.0.7
email-validator==2.1.0
```

---

## 🚀 Production Notes

For deploying to production:
1. Change `SECRET_KEY` to a strong random value
2. Switch to PostgreSQL or MySQL for the database
3. Use a WSGI server (Gunicorn/uWSGI) behind Nginx
4. Store uploaded images in S3 or similar
5. Set `DEBUG=False`

```bash
# Example production run
gunicorn -w 4 -b 0.0.0.0:8000 "app:create_app()"
```

---

*Built with ❤️ using Python Flask · Drive Your Dream 🚗*
