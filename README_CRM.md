# Premium Flask CRM - Customer Relationship Management

A professional, high-performance CRM system built with **Flask**, **SQLite/MySQL**, and a modern **Glassmorphism UI**.

## 🚀 Key Features

- **Authentication & RBAC**: Secure login with Role-Based Access Control (Admin, Sales, Support).
- **Dashboard**: Real-time stats with interactive **Chart.js** visualizations.
- **Customer Management**: Full CRUD operations with global search and city-based data.
- **Lead Pipeline**: Kanban-style lead tracking (New, Contacted, Interested, Converted).
- **Sales Deals**: Track deal value, stages, and close dates.
- **Support Tickets**: Integrated ticket system for customer issue resolution.
- **Activity Timeline**: Visual history of recent actions and events.
- **Responsive Design**: Mobile-friendly sidebar and glassmorphism cards.

## 🛠️ Technology Stack

- **Backend**: Python (Flask, SQLAlchemy, Flask-Login)
- **Database**: SQLite (Development) / MySQL (Production ready)
- **Frontend**: HTML5, Vanilla CSS3 (Glassmorphism), JavaScript (ES6)
- **Charts**: Chart.js
- **Icons**: FontAwesome 6

## 📦 Installation & Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Seed the Database**:
   This will create the tables and add demo data.
   ```bash
   python seed_data.py
   ```

3. **Run the Application**:
   ```bash
   python app.py
   ```

4. **Access the App**:
   Open `http://127.0.0.1:5003` in your browser.

## 🔑 Demo Credentials

- **Admin Account**:
  - Email: `admin@crm.com`
  - Password: `admin123`

## 📁 Project Structure

- `app.py`: Main application logic and routes.
- `models.py`: Database schema and relationships.
- `templates/`: Jinja2 HTML templates.
- `static/`: CSS styles, client-side scripts, and images.
- `seed_data.py`: Script to populate initial demo data.

---
*Built with ❤️ for Python Full Stack Excellence.*
