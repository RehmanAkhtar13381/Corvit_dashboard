# CORVIT Institute Dashboard
## Rawalpindi Campus — Management System

A complete Flask-based dashboard for CORVIT Institute with real data from the SQLite database.

---

## 📁 Project Structure

```
corvit_dashboard/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── database/
│   └── corvit.db           # SQLite database (all data)
└── templates/
    ├── base.html           # Shared layout (sidebar, topbar)
    ├── dashboard.html      # Main overview dashboard
    ├── students.html       # Students management
    ├── staff.html          # Staff directory
    ├── fees.html           # Fee collection & tracking
    ├── results.html        # Academic results
    ├── placements.html     # Career placements
    └── events.html         # Events & certifications
```

---

## ⚙️ Setup in PyCharm

### Step 1 — Open Project
1. Open PyCharm → **File → Open** → select `corvit_dashboard/` folder

### Step 2 — Create Virtual Environment
```bash
python -m venv venv
```
- In PyCharm: **Settings → Project → Python Interpreter → Add → Virtualenv**

### Step 3 — Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Run the Application
```bash
python app.py
```
Or in PyCharm: right-click `app.py` → **Run 'app'**

### Step 5 — Open in Browser
Navigate to: **http://127.0.0.1:5000**

---

## 📊 Dashboard Pages

| Page | URL | Description |
|------|-----|-------------|
| Overview | `/` | KPIs, charts, summary |
| Students | `/students` | Student records with search/filter |
| Staff | `/staff` | Staff directory |
| Fees | `/fees` | Fee collection tracking |
| Results | `/results` | Academic results & grades |
| Placements | `/placements` | Job placements & salary data |
| Events | `/events` | Events & certifications |

---

## 🗃️ Database Tables
- departments, programs, staff, students, batches
- subjects, enrollments, results, attendance
- fees, assignments, certifications, cert_enrollments
- placements, library_books, book_issues, events

---

## 🛠️ Tech Stack
- **Backend**: Python + Flask
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3, JavaScript (vanilla)
- **Charts**: Chart.js 4.x
- **Icons**: Font Awesome 6

---

*Developed for CORVIT Institute Rawalpindi*
