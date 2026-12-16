# 🤝 Premium Flask CRM

A full-stack Customer Relationship Management system built with **Flask**, **SQLite/MySQL**, and a modern **glassmorphism UI**. It manages customers, leads, deals, and support tickets in one place and gives management a live dashboard to track business performance.

## 🚀 Key Features

- 🔐 **Authentication & RBAC:** secure login with Admin, Sales, and Support roles
- 📊 **Dashboard:** KPI cards and a sales pipeline chart (customers, leads, deals, revenue, recent tickets) built with Chart.js
- 👥 **Customer management:** full CRUD with global search and city-based data
- 🧲 **Lead pipeline:** visual board to track leads stage by stage (New, Contacted, Interested, Converted)
- 💰 **Sales deals:** track deal value, stages, and close dates
- 🎫 **Support tickets:** integrated ticket system for resolving customer issues
- 🕒 **Activity timeline:** history of recent actions and events
- 📱 **Responsive design:** mobile-friendly sidebar and glass-style cards

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python, Flask, SQLAlchemy, Flask-Login |
| Database | SQLite (development) / MySQL (production-ready) |
| Frontend | HTML5, CSS3, JavaScript (ES6) |
| Charts & Icons | Chart.js, FontAwesome 6 |

## 📦 Installation & Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/saiswethasri1/Customer-Relationship-Management.git
   cd Customer-Relationship-Management
   ```
2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
3. **Seed the database** (creates tables and adds demo data)
   ```bash
   python seed_data.py
   ```
4. **Run the application**
   ```bash
   python run.py
   ```
5. **Open** `http://127.0.0.1:5003` in your browser

## 🔑 Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | `admin@crm.com` | `admin123` |

> ⚠️ Demo data only. Change these credentials before deploying anywhere public.

## 📁 Project Structure


```
├── app/              # Flask package: routes, models, app factory
├── templates/        # Jinja2 HTML templates
├── static/
│   ├── css/          # style.css + creative.css (background and fonts)
│   └── js/           # Chart.js
├── config.py         # App configuration
├── run.py            # Entry point
├── seed_data.py      # Demo data (use --reset to start fresh)
├── tests_crm.py      # Unit tests
└── requirements.txt
```

## 🎯 What I Learned
- Building a full-stack web app from frontend to database
- Implementing role-based access control and authentication
- Designing a KPI dashboard with Chart.js
- Modeling relational data with SQLAlchemy

## 👩‍💻 Author
**Suda Sai Swetha Sri**

[LinkedIn](https://www.linkedin.com/in/saiswethasri1/) | [Email](mailto:swethasuda04@gmail.com)
