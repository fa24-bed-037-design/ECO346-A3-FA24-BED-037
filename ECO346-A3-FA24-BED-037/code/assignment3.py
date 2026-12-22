# ECO346 Assignment 3 - Solar power across the world
# FA24-BED-037
# Needs: pip install geopandas pandas numpy matplotlib
# Run from the main folder of the repository:  python code/assignment3.py

import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FIG = "figures"
os.makedirs(FIG, exist_ok=True)
plt.rcParams["font.family"] = "DejaVu Sans"

GRAY = "#c9c9c9"                       # areas with no data
ORANGES = ["#feedde", "#fdbe85", "#fd8d3c", "#d94701", "#7f2704"]   # one hue, light to dark

# ---------------------------------------------------------------- read data
world = gpd.read_file(BASE + "geo/world_ne110.gpkg")
solar = pd.read_csv(BASE + "external/owid_energy_solar.csv")
countries = pd.read_csv(BASE + "countries.csv")
wdi = pd.read_csv(BASE + "wdi_multi.csv")

# focus country
N = 37
k = ((N - 1) % 217) + 1
focus = countries.iloc[k - 1]          # -1 because Python counts from 0
print("Focus country: k =", k, focus["iso3"], focus["country"])


# ================================================================ Question 1
def one_year(year):
    """Rows of one year with a solar share, without regional/income aggregates."""
    d = solar[(solar["year"] == year) & solar["solar_share_elec"].notna()]
    d = d[d["iso_code"].notna()]
    return d[~d["iso_code"].str.startswith("OWID_")]


s23 = one_year(2023)
print("\nQ1.1 countries left in 2023:", len(s23))

print("\nQ1.2 map units with a value, by join key")
for key in ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]:
    print("  ", key, world[key].isin(s23["iso_code"]).sum(), "of", len(world))
print("   units where ISO_A3 is -99:", list(world.loc[world["ISO_A3"] == "-99", "ADMIN"]))

KEY = "ISO_A3_EH"                      # the best key
no_value = world[~world[KEY].isin(s23["iso_code"]) & (world["ADMIN"] != "Antarctica")]
no_unit = s23[~s23["iso_code"].isin(world[KEY])]
print("\nQ1.3 map units without a value:", list(no_value["ADMIN"]))
print("     data rows without a map unit:", len(no_unit))
print("     their median population:", int(no_unit["population"].median()))

f23 = s23.loc[s23["iso_code"] == focus["iso3"], "solar_share_elec"]
print("\nQ1.4", focus["country"], "2023 value:", f23.iloc[0] if len(f23) else "no value",
      "| has a map unit:", bool((world[KEY] == focus["iso3"]).any()))

# join and leave out Antarctica
m = world.merge(s23[["iso_code", "solar_share_elec"]], left_on=KEY, right_on="iso_code", how="left")
m = m[m["ADMIN"] != "Antarctica"]


def draw(ax, gdf, col, breaks, crs):
    """Choropleth with fixed classes; gray where the value is missing."""
    g = gdf.to_crs(crs)
    norm = BoundaryNorm(breaks, len(ORANGES))
    g.plot(ax=ax, color=GRAY, edgecolor="white", linewidth=0.3)
    g[g[col].notna()].plot(ax=ax, column=col, cmap=ListedColormap(ORANGES), norm=norm,
                           edgecolor="#8a8a8a", linewidth=0.25)
    ax.set_axis_off()


def legend(where, labels, title, **kw):
    h = [Patch(facecolor=c, edgecolor="#8a8a8a", linewidth=0.5, label=l) for c, l in zip(ORANGES, labels)]
    h.append(Patch(facecolor=GRAY, label="No data"))
    where.legend(handles=h, title=title, frameon=False, fontsize=9, title_fontsize=9, **kw)


SHARE_BREAKS = [0, 1, 5, 10, 20, 40.01]
SHARE_LABELS = ["0 to 1", "1 to 5", "5 to 10", "10 to 20", "20 to 40"]
TITLE = "Solar share of electricity generation, 2023"
SOURCE = "Source: Our World in Data energy dataset"

fig, ax = plt.subplots(figsize=(11, 6))
draw(ax, m, "solar_share_elec", SHARE_BREAKS, "EPSG:8857")
ax.set_title(TITLE, fontsize=14, fontweight="bold", loc="left", pad=26)
ax.text(0, 1.015, SOURCE + ".  Projection: Equal Earth (EPSG:8857). Antarctica left out.",
        transform=ax.transAxes, fontsize=9.5, color="#444444")
legend(fig, SHARE_LABELS, "% of electricity", loc="lower center", ncol=6, bbox_to_anchor=(0.5, 0.0))
fig.savefig(f"{FIG}/q1_solar_2023_equal_earth.svg", bbox_inches="tight")

# ================================================================ Question 2
w = world[world["ADMIN"] != "Antarctica"]
area = pd.DataFrame({
    "Web Mercator": w.to_crs("EPSG:3857").area.groupby(w["CONTINENT"]).sum(),
    "Equal Earth": w.to_crs("EPSG:8857").area.groupby(w["CONTINENT"]).sum()})
area = (area / area.sum() * 100).round(1)
print("\nQ2.1 share of total area (%)\n", area)

fig, axs = plt.subplots(1, 2, figsize=(14, 5.3), gridspec_kw={"width_ratios": [1, 1.45]})
for ax, crs, name in [(axs[0], "EPSG:3857", "Web Mercator (EPSG:3857)"),
                      (axs[1], "EPSG:8857", "Equal Earth (EPSG:8857)")]:
    draw(ax, m, "solar_share_elec", SHARE_BREAKS, crs)
    ax.set_title("Projection: " + name, fontsize=11)
fig.suptitle(TITLE + ", in two projections", fontsize=14, fontweight="bold", x=0.02, ha="left")
fig.text(0.02, 0.885, SOURCE + ". Antarctica left out.", fontsize=9.5, color="#444444")
legend(fig, SHARE_LABELS, "% of electricity", loc="lower center", ncol=6, bbox_to_anchor=(0.5, 0.0))
fig.subplots_adjust(left=0.02, right=0.98, top=0.80, bottom=0.12, wspace=0.04)
fig.savefig(f"{FIG}/q2_mercator_vs_equal_earth.svg", bbox_inches="tight")

# ================================================================ Question 3
s13 = one_year(2013)
ch = s13[["iso_code", "solar_share_elec"]].merge(
    s23[["iso_code", "solar_share_elec"]], on="iso_code", suffixes=("_13", "_23"))
ch["change"] = ch["solar_share_elec_23"] - ch["solar_share_elec_13"]
mc = world.merge(ch, left_on=KEY, right_on="iso_code", how="left")
mc = mc[mc["ADMIN"] != "Antarctica"]
has = mc[mc["change"].notna()]
top = has.loc[has["change"].idxmax()]
print("\nQ3.1 countries on the map with a change:", len(has))
print("     fall:", (has["change"] < 0).sum(), has.loc[has["change"] < 0, ["ADMIN", "change"]].values.tolist())
print("     exactly zero:", (has["change"] == 0).sum())
print("     largest increase:", top["ADMIN"], round(top["change"], 1))
fc = ch.loc[ch["iso_code"] == focus["iso3"]]
print("     focus country change:", fc["change"].round(1).tolist() or "no change can be computed",
      "(from", fc["solar_share_elec_13"].tolist(), "to", fc["solar_share_elec_23"].tolist(), ")")

CH_BREAKS = [-0.01, 1, 5, 10, 20, 40.01]
CH_LABELS = ["0 to 1", "1 to 5", "5 to 10", "10 to 20", "20 to 40"]
fig, ax = plt.subplots(figsize=(11, 6))
draw(ax, mc, "change", CH_BREAKS, "EPSG:8857")
ax.set_title("Change in solar share of electricity generation, 2013 to 2023",
             fontsize=14, fontweight="bold", loc="left", pad=26)
ax.text(0, 1.015, SOURCE + ".  Projection: Equal Earth (EPSG:8857). Antarctica left out.",
        transform=ax.transAxes, fontsize=9.5, color="#444444")
legend(fig, CH_LABELS, "Percentage points", loc="lower center", ncol=6, bbox_to_anchor=(0.5, 0.0))
fig.text(0.5, -0.02, "Only one country fell: Slovakia (-0.004 points). It is in the lightest class.",
         ha="center", fontsize=9, color="#444444")
fig.savefig(f"{FIG}/q3_change_2013_2023.svg", bbox_inches="tight")

# ================================================================ Bonus: Dorling cartogram
pop = wdi.loc[wdi["year"] == 2023, ["iso3", "pop"]].dropna()
d = m.merge(pop, left_on=KEY, right_on="iso3", how="inner").to_crs("EPSG:8857")
# start each circle at the middle of the country's largest piece of land
big = d.geometry.apply(lambda g: max(g.geoms, key=lambda p: p.area) if g.geom_type == "MultiPolygon" else g)
start = np.column_stack([big.centroid.x, big.centroid.y]) / 1e6      # in 1000 km
r = np.sqrt(d["pop"].to_numpy() / d["pop"].max()) * 2.1              # area is proportional to population
xy = start.copy()
for step in range(3000):
    diff = xy[:, None, :] - xy[None, :, :]                           # push overlapping circles apart
    dist = np.sqrt((diff ** 2).sum(2)) + np.eye(len(d))
    overlap = np.clip(r[:, None] + r[None, :] + 0.03 - dist, 0, None)
    np.fill_diagonal(overlap, 0)
    weight = r[None, :] ** 2 / (r[:, None] ** 2 + r[None, :] ** 2)   # small circles move more
    xy += (diff / dist[:, :, None] * (overlap * weight)[:, :, None]).sum(1) * 0.5
    if step < 2000:
        xy += (start - xy) * 0.01                                    # pull back towards the real place
print("\nBonus: countries drawn:", len(d), "| largest overlap left:", round(overlap.max(), 3), "thousand km")
print("       in the map but without WDI population:",
      list(m.loc[~m[KEY].isin(pop["iso3"]), "ADMIN"]))
big5 = d.sort_values("pop", ascending=False)[["ADMIN", "pop", "solar_share_elec"]].head(8)
print(big5.to_string(index=False))

fig, ax = plt.subplots(figsize=(12, 7))
norm = BoundaryNorm(SHARE_BREAKS, len(ORANGES))
for (x, y), rad, v, name, p in zip(xy, r, d["solar_share_elec"], d["ADMIN"], d["pop"]):
    face = GRAY if np.isnan(v) else ORANGES[int(norm(v))]
    ax.add_patch(plt.Circle((x, y), rad, facecolor=face, edgecolor="#8a8a8a", linewidth=0.4))
    if p > 8.0e7:
        short = {"United States of America": "USA", "Democratic Republic of the Congo": "DR\nCongo"}.get(name, name)
        dark = (not np.isnan(v)) and v >= 10
        ax.text(x, y, short, ha="center", va="center", color="white" if dark else "black",
                fontsize=min(11, 2.6 * rad * 14 / max(len(t) for t in short.split("\n")) + 2))
ax.set_aspect("equal"); ax.autoscale_view(); ax.set_axis_off()
ax.set_title(TITLE + ", circles sized by population", fontsize=14, fontweight="bold", loc="left", pad=26)
ax.text(0, 1.015, SOURCE + "; population: World Bank WDI, 2023.  "
        "Dorling cartogram, start positions from Equal Earth.", transform=ax.transAxes, fontsize=9.5, color="#444444")
legend(fig, SHARE_LABELS, "% of electricity", loc="lower center", ncol=6, bbox_to_anchor=(0.5, 0.0))
fig.savefig(f"{FIG}/bonus_dorling_2023.svg", bbox_inches="tight")
print("\nDone: figures saved in", FIG)
