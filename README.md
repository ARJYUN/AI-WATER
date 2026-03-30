# AquaCore — AI Data Centre Water Management System

A full-stack web application to monitor and manage water consumption across AI data centres.

**Stack:** Flask · MySQL · HTML/CSS/JS · Chart.js

---

## Setup Instructions

### 1. Clone / download the project

```bash
git clone <repo-url>
cd aquacore
```

### 2. Create the MySQL database and run the schema

```bash
mysql -u root -p < schema.sql
```

### 3. Configure environment variables

```bash
cp .env.example .env
# Edit .env and fill in your DB credentials
```

### 4. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 5. Seed the database with sample data

```bash
python seed.py
```

### 6. Run the development server

```bash
flask run
```

Open your browser at **http://localhost:5000**

---

## Default Credentials

| Role  | Email                 | Password   |
|-------|-----------------------|------------|
| Admin | admin@aquacore.com    | admin123   |
| User  | alice@aquacore.com    | user123    |
| User  | bob@aquacore.com      | user123    |

---

## Features

- 🔐 Role-based authentication (Admin / User)
- 📊 Live dashboard with Chart.js visualisations
- 🏢 Data Centre & AI Workload management
- 💧 Water Consumption tracking with date filters
- ❄️ Cooling System efficiency monitoring
- 📋 Optimization audit log
- 👥 User & role management (admin only)
- 📈 Reports with trend charts
