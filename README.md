<<<<<<< HEAD
# IPL Analytics Dashboard 🏏

An interactive web-based dashboard built using **Python Flask, Pandas, Plotly, HTML5, CSS3 (Vanilla), and JavaScript** that parses, cleans, and visualizes historical Indian Premier League (IPL) matches and ball-by-ball delivery datasets (2008–2019).

Designed as a professional-grade internship assignment submission with responsive dark-themed glassmorphism elements, robust exception handling, and custom analytics models.

---

## ✨ Features

1.  **Overview Dashboard**: View global metrics (total matches, seasons, teams, venues) and core plots like matches played per season and overall win leaders.
2.  **Team Wins Analysis**: Dive deep into franchise win rates, season-wise win trends, and use the **Dynamic Head-to-Head Comparison** engine to compare any two teams.
3.  **Batsman Analytics**: Filter top run-scorers by season/team, view strike rate vs runs scatter plots, and use the **Live debounced AJAX Search bar** to filter players instantly.
4.  **Bowler Analytics**: View wicket leaderboards, economy vs wickets distributions, best bowling figures per match (e.g. `5/13`), and live search bowlers.
5.  **Toss Impact Analysis**: Inspect how winning the toss influences match outcomes (batting first vs chasing decisions).
6.  **Venue Analysis**: Compare pitches by reviewing average first vs second innings scores and chasing vs defending wins at each stadium.

---

## 🛠️ Technology Stack

*   **Backend**: Flask (Python 3)
*   **Data Processing**: Pandas, NumPy
*   **Frontend**: HTML5, Vanilla CSS3, Bootstrap 5, FontAwesome 6, JavaScript (ES6)
*   **Visualization**: Plotly.js (via Flask JSON serialization)
*   **Dataset**: Automated load of Cricsheet-style IPL matches and deliveries CSVs, with local cache fallback and optional source override via `MATCHES_URL` / `DELIVERIES_URL`.

---

## 🚀 Getting Started

### 1. Install Requirements
Make sure you have Python 3 installed. Navigate to the project root directory and install dependencies:
```bash
pip install -r requirements.txt
```

### 2. Start the Server
Run the Flask application:
```bash
python app.py
```
*Note: On the first boot, the system programmatically downloads the matches and deliveries datasets (approx. 25MB) directly into the `data/` directory. Subsequent boots load instantly.*

### 3. Access the Dashboard
Open your browser and navigate to:
[**http://127.0.0.1:5000**](http://127.0.0.1:5000)

---

## 📁 File Structure

```text
ipl-dashboard/
│
├── app.py                # Flask Backend & Routes
├── requirements.txt      # Python dependencies
├── README.md             # Setup guide and instructions
│
├── data/                 # Cached IPL CSV datasets
│   ├── matches.csv
│   └── deliveries.csv
│
├── utils/                # Service Layer
│   ├── data_loader.py    # Automatic download of datasets
│   ├── cleaner.py       # Data cleansing & standardization
│   ├── analytics.py      # Pandas aggregation logic
│   └── charts.py         # Plotly visualization configurations
│
├── templates/            # Jinja HTML Views
│   ├── base.html         # Sidebar, layout wrapper
│   ├── index.html        # Overview
│   ├── teams.html        # Team stats & H2H Comparison
│   ├── batsmen.html      # Batsman stats & live search
│   ├── bowlers.html      # Bowler stats & live search
│   ├── toss.html         # Toss correlation analysis
│   └── venues.html       # Venue analysis
│
└── static/               # CSS and JS assets
    ├── css/
    │   └── style.css     # Premium dark theme styles
    └── js/
        └── main.js       # Debounced AJAX queries, Plotly renderers
```

---

## ⚙️ Robustness & Fault Tolerance
*   **Schema-aware loading**: Validates required Cricsheet-style CSV columns and keeps the dashboard running even when data is missing or incomplete.
*   **Fault-tolerant cleaning**: Invalid or incomplete match and delivery rows are skipped and logged instead of causing a server crash.
*   **Date Formats**: Automatically handles mixed date patterns (ISO `YYYY-MM-DD` and standard `DD/MM/YY`) without record loss.
*   **Data Cleanliness**: Standardizes historical team names (e.g. merging Delhi Daredevils and Delhi Capitals when appropriate, correcting venues/cities).
*   **Jinja Fallbacks**: Routes have complete try-except catches that prevent server-side crashes (500 errors) by displaying elegant error alerts.
*   **Pandas Safety**: Safe divisions ensure that division-by-zero errors in averages and strike rates resolve to `0.0`.

---

## Screenshots

### Dashboard Overview
![Home](screenshots/home.png)

### Team Analytics
![Team](screenshots/Team.png)

### Batsman Analytics
![Batman](screenshots/Batman.png)

### Toss Analysis
![Toss](screenshots/Toss1.png)

### Venue Analytics
![venue](screenshots/venue.png)

---
## Dataset Handling

The datasets are automatically downloaded during the first application startup and cached locally inside the `data/` directory.
=======
# IPL-Analytics-Dashboard
Interactive IPL Analytics Dashboard using Flask, Pandas, and Plotly with fault-tolerant data processing and cricket insights.
>>>>>>> 10b22f6de0f6a8fd5a1f051dd976654372afe925
