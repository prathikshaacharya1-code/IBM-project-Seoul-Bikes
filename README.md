# Seoul Bike Sharing Demand — Data Analysis Report

> **MCA 1st Year Project · St. Aloysius College**  
> Student: **Prathiksha** · Roll No: **26250175** · Date: 19/12/2026

A fully self-contained, interactive data analysis report on the **Seoul Bike Sharing Demand** dataset from the [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/560/seoul+bike+sharing+demand).  
The project includes Python analysis scripts, pre-computed JSON outputs, and a single-file dark-mode HTML report with live charts and an AI assistant.

---

## 📁 Project Structure

```
seoul-bike-sharing/
├── data.csv                   # Raw dataset (8,760 hourly records)
├── analysis.py                # Core EDA: stats, KPIs, chart data → analysis_results.json
├── distribution_analysis.py   # Per-column histograms & box plots → distribution_data.json
├── correlation_analysis.py    # Correlation matrix, scatter, heatmap → correlation_data.json
├── analysis_results.json      # Output of analysis.py
├── distribution_data.json     # Output of distribution_analysis.py
├── correlation_data.json      # Output of correlation_analysis.py
└── report.html                # Standalone interactive report (no build needed)
```

---

## 📊 Dataset

| Property | Value |
|---|---|
| **Source** | UC Irvine Machine Learning Repository |
| **Records** | 8,760 hourly observations |
| **Period** | December 2017 – November 2018 |
| **Target** | Rented Bike Count (bikes per hour) |
| **Features** | Temperature, Humidity, Wind Speed, Visibility, Dew Point, Solar Radiation, Rainfall, Snowfall, Season, Holiday, Functioning Day |
| **Missing Values** | 0 |
| **Duplicates** | 0 |

---

## 🔍 Analysis Performed

### `analysis.py`
- Data cleaning and column normalization
- Descriptive statistics (mean, median, std, min, max) for all numeric columns
- Average bike rentals by **hour**, **month**, **season**, and **temperature bin**
- **Holiday vs Non-Holiday** comparison
- Pearson correlation of weather features with bike count
- Key insights: peak hour, busiest day, best month

### `distribution_analysis.py`
- **Histogram** (frequency bins) for all 9 numeric columns
- **Box plot** 5-number summary (min, Q1, median, Q3, max) with IQR-based whiskers
- Outlier detection (1.5 × IQR rule) with counts
- Skewness and kurtosis for each column

### `correlation_analysis.py`
- Full 9×9 **Pearson correlation matrix**
- Sorted correlations with bike count
- 600-point scatter sample for each weather variable vs bike count
- **Season × Hour heatmap** (average rentals)
- **Rain vs No Rain** and **Snow vs No Snow** comparisons
- Notable pairs with |r| ≥ 0.30

---

## 🌐 Report (`report.html`)

A single HTML file — no server, no install. Open directly in any modern browser.

### Layout
The report uses a **3-panel storytelling layout**:

| Panel | Width | Content |
|---|---|---|
| **Left** | 20% | Navigation with 11 chapter links, scroll-spy active state, reading progress bar |
| **Center** | 60% | All analysis sections, interactive ECharts charts, tabs, tables |
| **Right** | 20% | Student & project info, quick stats, Groq AI key activation |

### Sections (in story order)
1. **About the Dataset** — context, goals, and metadata tags
2. **Data Preview** — scrollable color-coded sample table with column legend
3. **Data Quality** — missing values, duplicates, valid rows
4. **Descriptive Statistics** — full summary table
5. **Key Metrics** — 6 KPI cards (peak hour, busiest day, etc.)
6. **Hourly & Monthly Demand** — line + bar + pie charts
7. **Weather & Holiday Impact** — bar charts, temperature bins, correlation bars
8. **Data Distribution** — tabbed histogram + box plot for each of 9 columns
9. **Correlation** — tabbed: matrix · bike-corr bar · scatter plots · season×hour heatmap · rain/snow box plots
10. **Key Insights** — 8 insight cards
11. **AI Assistant** — Groq-powered chat grounded on report data

### Key Findings
- **Peak hour**: 18:00 — average 1,554 bikes/hr
- **Best season**: Summer — average 1,034 bikes/hr
- **Worst season**: Winter — average 226 bikes/hr (−78% vs summer)
- **Temperature** is the strongest predictor: r = +0.563
- **Rain** reduces median demand by **45%** (574 → 316 bikes/hr)
- **Snow** reduces median demand by **66%** (574 → 196 bikes/hr)
- **Holidays** see **~29% fewer** rentals than regular days
- Bike count is **right-skewed** (skew = 1.14) — median (542) is well below mean (729)

---

## 🤖 AI Assistant

The report includes a built-in AI chat powered by **Groq** (free tier).

**How to use:**
1. Get a free API key at [console.groq.com](https://console.groq.com)
2. Open `report.html` in a browser
3. Paste your key (starts with `gsk_`) in the **right panel → AI Assistant**
4. Click **Activate Assistant** — the chat in Section 11 unlocks
5. Ask questions like:
   - *"What drives bike demand the most?"*
   - *"Why is the data right-skewed?"*
   - *"Compare rain vs no-rain demand"*

**Model:** `llama-3.3-70b-versatile`  
**Privacy:** Key is stored only in browser memory and never leaves your machine except to `api.groq.com`.

---

## ⚙️ Running the Python Scripts

### Prerequisites
```bash
pip install pandas numpy
```

### Run in order
```bash
# 1. Core analysis
python analysis.py

# 2. Distribution analysis
python distribution_analysis.py

# 3. Correlation analysis
python correlation_analysis.py
```

Each script reads `data.csv` and writes its own JSON output file.  
The `report.html` does **not** depend on these JSON files at runtime — all chart data is embedded directly in the HTML. The scripts are provided for reproducibility and further experimentation.

---

## 🛠️ Technologies

| Tool | Purpose |
|---|---|
| Python 3 · pandas · numpy | Data cleaning, analysis, JSON export |
| HTML5 · CSS3 (pure, no framework) | Report structure and dark-mode styling |
| [Apache ECharts 5](https://echarts.apache.org/) | Interactive charts (CDN) |
| Groq API · LLaMA 3.3 70B | AI assistant (optional, user-supplied key) |

---

## 🚀 Viewing the Report

No installation required. Just open the file:

```bash
# Option 1: Double-click report.html in your file manager

# Option 2: From terminal
start report.html          # Windows
open report.html           # macOS
xdg-open report.html       # Linux
```

Or host it on **GitHub Pages**:
1. Push the repo to GitHub
2. Go to **Settings → Pages → Source: main branch / root**
3. Your report will be live at `https://<username>.github.io/<repo>/report.html`

---

## 📄 License

This project is submitted as an academic assignment.  
Dataset: [Seoul Bike Sharing Demand](https://archive.ics.uci.edu/dataset/560/seoul+bike+sharing+demand) — UCI ML Repository (public domain).

---

<p align="center">Seoul Bike Sharing Demand · MCA 1st Year · St. Aloysius College · 2026</p>
