import pandas as pd
import json
import warnings
warnings.filterwarnings("ignore")

# ── 1. READ ──────────────────────────────────────────────────────────────────
df = pd.read_csv("data.csv", encoding="latin-1")

# ── 2. CLEAN ─────────────────────────────────────────────────────────────────
df.columns = df.columns.str.strip()

# Rename for convenience
df.rename(columns={
    "Rented Bike Count":          "bikes",
    "Temperature(°C)":            "temp",
    "Humidity(%)":                "humidity",
    "Wind speed (m/s)":           "wind",
    "Visibility (10m)":           "visibility",
    "Dew point temperature(°C)":  "dew_point",
    "Solar Radiation (MJ/m2)":    "solar",
    "Rainfall(mm)":               "rainfall",
    "Snowfall (cm)":              "snowfall",
    "Functioning Day":            "functioning",
}, inplace=True)

# Fix column names regardless of encoding artefacts
col_map = {}
for c in df.columns:
    if "Temp" in c or "temp" in c.lower():
        col_map[c] = "temp"
    elif "Humid" in c or "humid" in c.lower():
        col_map[c] = "humidity"
    elif "Wind" in c or "wind" in c.lower():
        col_map[c] = "wind"
    elif "Visib" in c or "visib" in c.lower():
        col_map[c] = "visibility"
    elif "Dew" in c or "dew" in c.lower():
        col_map[c] = "dew_point"
    elif "Solar" in c or "solar" in c.lower():
        col_map[c] = "solar"
    elif "Rain" in c or "rain" in c.lower():
        col_map[c] = "rainfall"
    elif "Snow" in c or "snow" in c.lower():
        col_map[c] = "snowfall"
    elif "Bike" in c or "bike" in c.lower():
        col_map[c] = "bikes"
    elif "Funct" in c or "funct" in c.lower():
        col_map[c] = "functioning"
df.rename(columns=col_map, inplace=True)

df["Date"] = pd.to_datetime(df["Date"], dayfirst=True)
df["Month"] = df["Date"].dt.month
df["MonthName"] = df["Date"].dt.strftime("%b")

# Keep only functioning days for most analyses
df_func = df[df["functioning"] == "Yes"].copy()

missing = df.isnull().sum().to_dict()
total_rows   = len(df)
clean_rows   = len(df_func)
duplicate_rows = int(df.duplicated().sum())

# ── 3. DESCRIPTIVE STATISTICS ────────────────────────────────────────────────
num_cols = ["bikes", "temp", "humidity", "wind", "visibility", "solar", "rainfall", "snowfall"]
stats = df_func[num_cols].describe().round(2)

stats_out = {}
for col in num_cols:
    stats_out[col] = {
        "mean":  round(float(stats.loc["mean", col]), 2),
        "std":   round(float(stats.loc["std",  col]), 2),
        "min":   round(float(stats.loc["min",  col]), 2),
        "max":   round(float(stats.loc["max",  col]), 2),
        "median":round(float(df_func[col].median()), 2),
    }

# ── 4. CHART DATA ────────────────────────────────────────────────────────────

# 4a. Avg bikes by hour
hourly = df_func.groupby("Hour")["bikes"].mean().round(1)
chart_hourly = {"hours": hourly.index.tolist(), "values": hourly.values.tolist()}

# 4b. Avg bikes by season
seasonal = df_func.groupby("Seasons")["bikes"].mean().round(1).sort_values(ascending=False)
chart_seasonal = {"seasons": seasonal.index.tolist(), "values": seasonal.values.tolist()}

# 4c. Avg bikes by month
month_order = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
monthly = df_func.groupby("MonthName")["bikes"].mean().round(1).reindex(month_order).dropna()
chart_monthly = {"months": monthly.index.tolist(), "values": monthly.values.tolist()}

# 4d. Holiday vs No Holiday
holiday = df_func.groupby("Holiday")["bikes"].mean().round(1)
chart_holiday = {"labels": holiday.index.tolist(), "values": holiday.values.tolist()}

# 4e. Temperature bins vs avg bikes
df_func = df_func.copy()
df_func["temp_bin"] = pd.cut(df_func["temp"], bins=[-20,-10,0,10,20,30,40],
                              labels=["<-10","-10–0","0–10","10–20","20–30","30–40"])
temp_bike = df_func.groupby("temp_bin", observed=True)["bikes"].mean().round(1)
chart_temp = {"bins": temp_bike.index.astype(str).tolist(), "values": temp_bike.values.tolist()}

# 4f. Correlation of numeric features with bike count
corr = df_func[num_cols].corr()["bikes"].drop("bikes").round(3).sort_values()
chart_corr = {"features": corr.index.tolist(), "values": corr.values.tolist()}

# 4g. Top 5 peak hours total rental
top_hours = df_func.groupby("Hour")["bikes"].sum().nlargest(5).sort_index()
chart_top_hours = {"hours": [str(h) for h in top_hours.index.tolist()],
                   "values": top_hours.values.tolist()}

# ── 5. KEY INSIGHTS ───────────────────────────────────────────────────────────
peak_hour   = int(hourly.idxmax())
peak_season = seasonal.idxmax()
best_month  = monthly.idxmax()
avg_daily   = round(float(df_func.groupby("Date")["bikes"].sum().mean()), 0)
max_day     = df_func.groupby("Date")["bikes"].sum().idxmax().strftime("%d %b %Y")
max_day_cnt = int(df_func.groupby("Date")["bikes"].sum().max())

insights = {
    "total_rows":      total_rows,
    "clean_rows":      clean_rows,
    "duplicate_rows":  duplicate_rows,
    "peak_hour":       peak_hour,
    "peak_season":     peak_season,
    "best_month":      best_month,
    "avg_daily_rentals": avg_daily,
    "busiest_day":     max_day,
    "busiest_day_count": max_day_cnt,
    "missing_values":  missing,
}

# ── 6. SAVE RESULTS ──────────────────────────────────────────────────────────
results = {
    "insights":     insights,
    "stats":        stats_out,
    "chart_hourly": chart_hourly,
    "chart_seasonal": chart_seasonal,
    "chart_monthly":  chart_monthly,
    "chart_holiday":  chart_holiday,
    "chart_temp":     chart_temp,
    "chart_corr":     chart_corr,
    "chart_top_hours": chart_top_hours,
}

with open("analysis_results.json", "w") as f:
    json.dump(results, f, indent=2)

print("DONE")
print(json.dumps(results, indent=2))
