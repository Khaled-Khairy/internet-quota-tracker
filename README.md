# Internet Quota Tracker 🌐

A production-quality Python desktop application for tracking internet consumption across Egyptian ISP quota buckets (Main Quota, PS Quota, etc.).

Built with CustomTkinter, SQLite, Matplotlib, and more.

---

## Features

- 📊 **Dashboard** — Real-time overview with stat cards, progress bars, and alerts
- 📝 **Daily Recording** — Enter remaining quota; usage calculated automatically
- 📋 **History** — Searchable, filterable, editable record table
- 📈 **Charts** — Daily, weekly, monthly usage trends (line & bar)
- 🔍 **Advanced Analytics** — Weekday analysis, consumption heatmap, monthly comparison
- 🔮 **Predictions** — Quota depletion forecast, burn rate, reset countdown
- 📄 **Reports** — Generate PDF and Excel reports
- 📥 **Import/Export** — CSV and Excel import/export
- 🏢 **Multi-ISP Support** — Profiles for WE, Orange, Vodafone, Etisalat
- 🎯 **Goals** — Set daily/weekly/monthly consumption targets
- 💾 **Backup** — Manual & automatic database backups
- 🌙 **Dark/Light Theme** — Toggle with automatic persistence

---

## Installation

### Prerequisites

- Python 3.12 or newer
- pip

### Steps

```bash
# 1. Navigate to the project directory
cd internet_quota_tracker

# 2. Create a virtual environment (recommended)
python -m venv .venv

# 3. Activate the virtual environment
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the application
python main.py
```

---

## Usage

### First Launch

On first launch, the app automatically:
1. Creates the SQLite database
2. Sets up a default **WE** profile with:
   - Main Quota: 140 GB
   - PS Quota: 40 GB
3. Creates a daily backup

### Daily Workflow

1. Open the app
2. Go to **Record** page
3. Enter today's remaining quota values
4. The system automatically calculates daily usage
5. View the **Dashboard** for an overview

### Importing Existing Data

Go to **Import** and upload a CSV file with this format:

```csv
Date,Main,PS
2026-06-01,120,35
2026-06-02,118,34
```

---

## Project Structure

```
internet_quota_tracker/
├── main.py                 # Entry point
├── requirements.txt        # Dependencies
├── build.spec              # PyInstaller config
├── database/               # SQLite connection, schema, migrations
├── models/                 # Data classes
├── services/               # Business logic
├── reports/                # PDF & Excel generators
├── ui/
│   ├── app.py              # Main window & navigation
│   ├── theme.py            # Color palettes & tokens
│   ├── components/         # Reusable widgets
│   └── pages/              # Application pages
├── utils/                  # Validators, formatters, constants
├── data/                   # SQLite database (auto-created)
└── backup/                 # Database backups (auto-created)
```

---

## Building a Portable EXE

```bash
# Install PyInstaller
pip install pyinstaller

# Build using the spec file
pyinstaller build.spec

# Or quick build
pyinstaller --onefile --windowed --name "InternetQuotaTracker" main.py
```

The executable will be in the `dist/` folder.

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| UI Framework | CustomTkinter 5.2+ |
| Database | SQLite 3 |
| Charts | Matplotlib 3.8+ |
| Data Analysis | Pandas 2.1+ |
| PDF Reports | ReportLab 4.0+ |
| Excel Reports | OpenPyXL 3.1+ |
| Notifications | Plyer 2.1+ |
| Language | Python 3.12+ |

---

## License

MIT License — feel free to use and modify.
