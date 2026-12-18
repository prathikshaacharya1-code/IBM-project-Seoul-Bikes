import pandas as pd
import numpy as np
import json
import warnings
warnings.filterwarnings("ignore")

df = pd.read_csv("data.csv", encoding="latin-1")
df.columns = df.columns.str.strip()

# Normalize column names
col_map = {}
for c in df.columns:
    cl = c.lower()
    if "bike" in cl:       col_map[c] = "bikes"
    elif "temp" in cl and "dew" not in cl: col_map[c] = "temp"
    elif "humid" in cl:    col_map[c] = "humidity"
    elif "wind" in cl:     col_map[c] = "wind"
    elif "visib" in cl:    col_map[c] = "visibility"
    elif "dew" in cl:      col_map[c] = "dew_point"
    elif "solar" in cl:    col_map[c] = "solar"
    elif "rain" in cl:     col_map[c] = "rainfall"
    elif "snow" in cl:     col_map[c] = "snowfall"
    elif "funct" in cl:    col_map[c] = "functioning"
df.rename(columns=col_map, inplace=True)

df_func = df[df["functioning"] == "Yes"].copy()

num_cols = [
    ("bikes",      "Rented Bike Count",        "bikes/hr"),
    ("temp",       "Temperature",               "°C"),
    ("humidity",   "Humidity",                  "%"),
    ("wind",       "Wind Speed",                "m/s"),
    ("visibility", "Visibility",                "10m"),
    ("dew_point",  "Dew Point Temperature",     "°C"),
    ("solar",      "Solar Radiation",           "MJ/m²"),
    ("rainfall",   "Rainfall",                  "mm"),
    ("snowfall",   "Snowfall",                  "cm"),
]

out = {}

for col, label, unit in num_cols:
    series = df_func[col].dropna()

    # ── histogram bins (20 bins, or fewer for sparse cols) ──────────────
    n_bins = 20
    if col in ("rainfall", "snowfall", "solar"):
        n_bins = 15
    counts, edges = np.histogram(series, bins=n_bins)
    bin_labels = [f"{edges[i]:.1f}–{edges[i+1]:.1f}" for i in range(len(edges)-1)]

    # ── box plot 5-number summary ───────────────────────────────────────
    q1  = float(np.percentile(series, 25))
    q3  = float(np.percentile(series, 75))
    iqr = q3 - q1
    med = float(np.median(series))
    mn  = float(series.min())
    mx  = float(series.max())
    # whiskers: 1.5×IQR rule
    lower_w = max(mn, q1 - 1.5 * iqr)
    upper_w = min(mx, q3 + 1.5 * iqr)
    outliers_low  = series[series < lower_w].tolist()
    outliers_high = series[series > upper_w].tolist()
    # sample up to 60 outliers for display
    out_low_sample  = sorted(outliers_low)[:30]
    out_high_sample = sorted(outliers_high, reverse=True)[:30]

    # ── skewness & kurtosis ─────────────────────────────────────────────
    skew = round(float(series.skew()), 3)
    kurt = round(float(series.kurt()), 3)
    if   skew >  1:  skew_label = "Highly Right-Skewed"
    elif skew >  0.5: skew_label = "Moderately Right-Skewed"
    elif skew < -1:  skew_label = "Highly Left-Skewed"
    elif skew < -0.5: skew_label = "Moderately Left-Skewed"
    else:             skew_label = "Approximately Symmetric"

    out[col] = {
        "label":     label,
        "unit":      unit,
        "hist": {
            "bins":   bin_labels,
            "counts": counts.tolist()
        },
        "box": {
            "min":     round(mn, 2),
            "q1":      round(q1, 2),
            "median":  round(med, 2),
            "q3":      round(q3, 2),
            "max":     round(mx, 2),
            "lower_w": round(lower_w, 2),
            "upper_w": round(upper_w, 2),
            "outliers_low":  [round(v,2) for v in out_low_sample],
            "outliers_high": [round(v,2) for v in out_high_sample],
            "n_outliers_low":  len(outliers_low),
            "n_outliers_high": len(outliers_high),
        },
        "skewness":    skew,
        "skew_label":  skew_label,
        "kurtosis":    kurt,
        "mean":        round(float(series.mean()), 2),
        "std":         round(float(series.std()),  2),
    }

with open("distribution_data.json", "w") as f:
    json.dump(out, f, indent=2)

print("DONE")
print(json.dumps(out, indent=2))
