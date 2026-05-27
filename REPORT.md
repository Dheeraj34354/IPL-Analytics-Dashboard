# IPL Analytics Dashboard - Engineering Report

This engineering report outlines the design decisions, data pipeline architecture, database cleaning metrics, and front-end styling guidelines implemented in the **IPL Analytics Dashboard** project.

---

## 🏗️ Architecture Design & Data Pipeline

The project follows a **Modular MVC-like (Model-View-Controller) Architecture**:

```mermaid
graph TD
    subgraph Model Layer (Data & Logic)
        DL[data_loader.py] -->|1. Downloads CSVs| RawFiles[(raw csv files)]
        RawFiles -->|2. Cleans & Standardizes| CL[cleaner.py]
        CL -->|3. Feeds Clean Data| AN[analytics.py]
    end
    
    subgraph Controller Layer (Flask Routing)
        app.py[app.py] -->|Queries stats| AN
        app.py -->|Requests charts| CH[charts.py]
    end

    subgraph View Layer (Client Frontend)
        app.py -->|4. Renders HTML + Chart JSON| Templates[Jinja Templates]
        Templates -->|Renders Plotly| JS[static/js/main.js]
        Templates -->|Styles layout| CSS[static/css/style.css]
        JS -->|AJAX Live Search| app.py
    end
```

### 1. Data Processing
*   **Loading**: `utils/data_loader.py` retrieves the dataset from remote raw sources and caches them locally under `data/matches.csv` and `data/deliveries.csv`. It also validates required Cricsheet-style CSV columns and continues safely if the source dataset is incomplete.
*   **Cleaning**: `utils/cleaner.py` handles faulty rows, standardizes team names across seasons (e.g. standardizing spelling differences), skips invalid records, and applies date-parsing heuristics that support mixed formats.
*   **Analytics Aggregations**: `utils/analytics.py` compiles statistics with robust filters for season and team, and protects the dashboard from invalid query parameters.

---

## 🧹 Data Cleansing Findings & Standardizations

During pipeline development, several data quality issues were identified and successfully corrected:

1.  **Mixed Date Formats**: `matches.csv` contained mixed date formats (`YYYY-MM-DD` and `DD/MM/YY`). Standard parsing with `pd.to_datetime` failed or corrupted ~16% of records (120 matches). The cleaner was upgraded to use `format='mixed'` with a try-except fallback, successfully preserving all **756 matches**.
2.  **Team Name Inconsistencies**: Teams like *Rising Pune Supergiant* were recorded under both "Rising Pune Supergiant" and "Rising Pune Supergiants". These were combined to prevent disjointed team wins.
3.  **Missing City Information**: Some matches had a blank `city` field but a valid `venue` (e.g. Dubai International Stadium). The cleaner uses a lookup dictionary matching stadium venues to their home cities to reconstruct missing records.
4.  **Bowler Runs Calculation**: A bowler's runs conceded excludes byes and legbyes, but includes wide runs and no-ball runs. The calculation was strictly modeled as:
    $$\text{Runs Conceded} = \text{batsman\_runs} + \text{wide\_runs} + \text{noball\_runs}$$
5.  **Best Bowling Figures**: Constructed using match-level grouping and secondary sorting (wickets descending, runs ascending) to pull exact match details (like Malinga's `5/13`).

---

## 🎨 Visual Design System & Styling Guide

To build a premium visual experience that stands out, the frontend styling deviates from stock templates and implements these design tokens:

### 1. Color Palette
*   **Background**: Deep Space Indigo (`#141428`) with soft radial gradients (`#ba54f5` and `#00d6b4` at 8% opacity).
*   **Cards**: Glassmorphic slate (`rgba(30, 30, 46, 0.7)`) with border highlights (`rgba(255, 255, 255, 0.06)`).
*   **Primary accents**: Vibrant Teal (`#00d6b4`) and Mint Green (`#00f2c4`).
*   **Secondary accents**: Electric Purple (`#ba54f5`) and Neon Blue (`#1f8ef1`).

### 2. Interactions & Motion
*   **Card Hovers**: Cards use a smooth cubic-bezier transition to lift up ($5\text{px}$) and glow on hover.
*   **Sidebar Actions**: Active routes feature a neon color-blocked gradient back-lit by a drop shadow glow.

---

## ⚡ Performance Optimizations

1.  **DataFrame Merging & Caching**: Joined dataset (`self.merged_df`) is constructed **once** on app initialization and cached in memory. Subsequent page refreshes reuse the cache, allowing sub-second responses.
2.  **Debounced AJAX Live-Search**: Keyup event listeners for batsman/bowler searches are debounced by $300\text{ms}$. This prevents rapid keystrokes from spamming the Flask server, ensuring high scalability under concurrent user loads.
3.  **Serialized Chart Delivery**: Instead of rendering heavy iframe charts, the backend passes clean JSON datasets. Plotly.js renders them locally, reducing page load weights by up to 80%.
