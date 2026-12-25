# ComplaintHub — Setup & Run Guide

A full-stack civic complaint management system built with Python Flask,
SQLite, SQLAlchemy ORM, and Bootstrap 5 glassmorphism UI.

---

## Prerequisites

- Python 3.9+
- pip

---

## Quick Start (VS Code / Local)

```bash
# 1. Navigate to the project folder
cd complainthub

# 2. Create a virtual environment
python -m venv venv

# Windows:
venv\Scripts\activate

# Mac/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app (creates DB + seeds demo accounts automatically)
python run.py
```

Open your browser at: **http://localhost:5000**

---

## Demo Accounts

| Role  | Email                       | Password   |
|-------|-----------------------------|------------|
| Admin | admin@complainthub.com      | admin123   |
| User  | user@complainthub.com       | user123    |

---

## Project Structure

```
complainthub/
├── run.py                      ← Entry point (seeds DB & starts server)
├── config.py                   ← App configuration
├── requirements.txt            ← Python dependencies
├── complainthub.db             ← SQLite database (auto-created)
├── uploads/                    ← Uploaded complaint images
└── app/
    ├── __init__.py             ← App factory
    ├── models/
    │   ├── user.py             ← User model
    │   └── complaint.py        ← Complaint + ComplaintUpdate models
    ├── routes/
    │   ├── auth.py             ← Login, register, profile, logout
    │   ├── main.py             ← Index, dashboard, language toggle
    │   ├── complaints.py       ← Submit, list, detail, track
    │   └── admin.py            ← Admin dashboard, manage, analytics
    ├── static/
    │   ├── css/style.css       ← Premium glassmorphism UI
    │   ├── js/main.js          ← Theme toggle, animations, charts
    │   └── images/favicon.svg
    └── templates/
        ├── base.html           ← Shared layout, navbar, footer
        ├── index.html          ← Landing page with hero + stats
        ├── dashboard.html      ← User dashboard
        ├── about.html
        ├── contact.html
        ├── auth/
        │   ├── login.html
        │   ├── register.html
        │   └── profile.html
        ├── complaints/
        │   ├── submit.html     ← Complaint submission form
        │   ├── my_complaints.html
        │   ├── detail.html     ← Complaint detail + timeline
        │   └── track.html      ← Public ticket tracker
        └── admin/
            ├── dashboard.html  ← Stats + charts
            ├── complaints.html ← Filter & manage all complaints
            ├── complaint_detail.html ← Review & update
            ├── users.html      ← Manage users
            └── analytics.html  ← Full analytics with 6 charts
```

---

## Features

### Citizens
- Register & login with remember-me
- Submit complaints with title, description, category, priority, location, image
- Anonymous submission option
- Track complaints by ticket ID (public)
- View personal dashboard with stats and charts
- English ↔ Telugu language toggle
- Dark / Light mode

### Admins
- Admin dashboard with 7 KPI cards
- 6 interactive Chart.js charts (trend, donut, bar, polar, radar)
- Full complaint management (status, priority, assignment, notes)
- Activity timeline for every complaint
- User management (activate/deactivate, promote to admin)
- Analytics page with 12-month trend

---

## Complaint Flow

```
User Submits → pending → reviewing → in_progress → resolved
                                               ↘ rejected
```

## Categories
Infrastructure, Education, Health, Environment, Water Supply,
Electricity, Sanitation, Roads, Public Safety, Other

## Priority Levels
Low (green) | Medium (yellow) | High (red) | Critical (dark)
