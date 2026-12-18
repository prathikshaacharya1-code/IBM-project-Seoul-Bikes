import pandas as pd
import numpy as np
import json
import warnings
warnings.filterwarnings("ignore")

df = pd.read_csv("data.csv", encoding="latin-1")
df.columns = df.columns.str.strip()

col_map = {}
for c in df.columns:
    cl = c.lower()
    if "bike" in cl:                          col_map[c] = "bikes"
    elif "temp" in cl and "dew" not in cl:    col_map[c] = "temp"
    elif "humid" in cl:                       col_map[c] = "humidity"
    elif "wind" in cl:                        col_map[c] = "wind"
    elif "visib" in cl:                       col_map[c] = "visibility"
    elif "dew" in cl:                         col_map[c] = "dew_point"
    elif "solar" in cl:                       col_map[c] = "solar"
    elif "rain" in cl:                        col_map[c] = "rainfall"
    elif "snow" in cl:                        col_map[c] = "snowfall"
    elif "funct" in cl:                       col_map[c] = "functioning"
df.rename(columns=col_map, inplace=True)

df_func = df[df["functioning"] == "Yes"].copy()

num_cols = ["bikes","temp","humidity","wind","visibility","dew_point","solar","rainfall","snowfall"]
labels   = ["Bike Count","Temperature","Humidity","Wind Speed","Visibility","Dew Point","Solar Rad.","Rainfall","Snowfall"]

# ── 1. FULL CORRELATION MATRIX ───────────────────────────────────────────────
corr_matrix = df_func[num_cols].corr().round(3)
corr_out = {}
for r in num_cols:
    corr_out[r] = {c: float(corr_matrix.loc[r, c]) for c in num_cols}

# ── 2. SORTED CORRELATION WITH BIKE COUNT ───────────────────────────────────
bike_corr = corr_matrix["bikes"].drop("bikes").sort_values()
bike_corr_out = {"features": bike_corr.index.tolist(), "values": bike_corr.values.tolist()}

# ── 3. SCATTER SAMPLE DATA (bikes vs each weather var) ──────────────────────
# sample 500 points per pair for display
np.random.seed(42)
sample_idx = np.random.choice(len(df_func), min(600, len(df_func)), replace=False)
sample = df_func.iloc[sample_idx]

scatter_out = {}
weather_vars = ["temp","humidity","wind","visibility","dew_point","solar","rainfall","snowfall"]
for v in weather_vars:
    scatter_out[v] = {
        "x": sample[v].round(2).tolist(),
        "y": sample["bikes"].tolist()
    }

# ── 4. AVG BIKES BY SEASON × HOUR (heat-map style) ──────────────────────────
pivot = df_func.groupby(["Seasons","Hour"])["bikes"].mean().round(1).unstack()
seasons_order = ["Spring","Summer","Autumn","Winter"]
pivot = pivot.reindex(seasons_order)
heatmap_out = {
    "seasons": pivot.index.tolist(),
    "hours":   [str(h) for h in pivot.columns.tolist()],
    "data":    []
}
for s_i, season in enumerate(pivot.index):
    for h_i, hour in enumerate(pivot.columns):
        heatmap_out["data"].append([h_i, s_i, round(float(pivot.loc[season, hour]), 1)])

# ── 5. TEMP vs HUMIDITY (coloured by bikes) – scatter ───────────────────────
th_sample = df_func.iloc[sample_idx]
temp_hum_scatter = {
    "temp":  th_sample["temp"].round(1).tolist(),
    "humidity": th_sample["humidity"].tolist(),
    "bikes": th_sample["bikes"].tolist()
}

# ── 6. AVG BIKES: RAIN vs NO RAIN / SNOW vs NO SNOW ─────────────────────────
df_func["rainy"]  = df_func["rainfall"] > 0
df_func["snowy"]  = df_func["snowfall"] > 0
rain_comp = df_func.groupby("rainy")["bikes"].mean().round(1)
snow_comp = df_func.groupby("snowy")["bikes"].mean().round(1)

precip_out = {
    "rain_labels": ["No Rain","Rain"],
    "rain_values": [float(rain_comp.get(False, 0)), float(rain_comp.get(True, 0))],
    "snow_labels": ["No Snow","Snow"],
    "snow_values": [float(snow_comp.get(False, 0)), float(snow_comp.get(True, 0))]
}

# ── 7. PAIRWISE STRONG CORRELATIONS (|r| > 0.3, excluding self) ─────────────
strong_pairs = []
seen = set()
for i, r in enumerate(num_cols):
    for j, c in enumerate(num_cols):
        if r == c: continue
        key = tuple(sorted([r, c]))
        if key in seen: continue
        seen.add(key)
        val = float(corr_matrix.loc[r, c])
        if abs(val) >= 0.30:
            strong_pairs.append({
                "col_a": r, "label_a": labels[num_cols.index(r)],
                "col_b": c, "label_b": labels[num_cols.index(c)],
                "r": round(val, 3),
                "strength": "Strong" if abs(val) >= 0.6 else "Moderate",
                "direction": "Positive" if val > 0 else "Negative"
            })
strong_pairs.sort(key=lambda x: abs(x["r"]), reverse=True)

out = {
    "corr_matrix": corr_out,
    "num_cols":    num_cols,
    "labels":      labels,
    "bike_corr":   bike_corr_out,
    "scatter":     scatter_out,
    "heatmap":     heatmap_out,
    "temp_hum":    temp_hum_scatter,
    "precip":      precip_out,
    "strong_pairs":strong_pairs,
}

with open("correlation_data.json","w") as f:
    json.dump(out, f, indent=2)

print("DONE")
# print summary only
print(f"\nCorrelation matrix shape: {len(num_cols)}x{len(num_cols)}")
print(f"\nBike Count correlations:")
for feat, val in zip(bike_corr_out["features"], bike_corr_out["values"]):
    print(f"  {feat:20s}: {val:+.3f}")
print(f"\nStrong pairs (|r|>=0.30): {len(strong_pairs)}")
for p in strong_pairs:
    print(f"  {p['label_a']:20s} vs {p['label_b']:20s}: r={p['r']:+.3f}  [{p['strength']} {p['direction']}]")
print(f"\nRain impact:  No Rain={precip_out['rain_values'][0]}, Rain={precip_out['rain_values'][1]}")
print(f"Snow impact:  No Snow={precip_out['snow_values'][0]}, Snow={precip_out['snow_values'][1]}")
