"""ECO346 Lab Exam, Q13, change W1 - FA24-BED-091.
Solar share of electricity in 2018 beside the Assignment 3 map of 2023,
with the same palette and the same colour limits."""
import io
import urllib.request
import warnings
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.cm import ScalarMappable
from matplotlib.colors import BoundaryNorm
from matplotlib.patches import Patch

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FIGURES = Path(__file__).resolve().parent.parent / "figures"
FIGURES.mkdir(exist_ok=True)
BINS = [0, 1, 3, 6, 10, 15, 20, 50]      # same classes as Assignment 3
GREY = "#bdbdbd"
KEY = "ISO_A3_EH"                         # best key in Assignment 3
YEARS = [2018, 2023]

warnings.filterwarnings("ignore", message=".*non conformant file extension.*")
world = gpd.read_file(io.BytesIO(urllib.request.urlopen(BASE + "geo/world_ne110.gpkg").read()))
solar = pd.read_csv(BASE + "external/owid_energy_solar.csv")
countries = pd.read_csv(BASE + "countries.csv")

# Keep real countries with a value, as in Assignment 3
real = solar["iso_code"].notna() & ~solar["iso_code"].str.startswith("OWID_", na=False)
clean = solar[real & solar["solar_share_elec"].notna()]
for year in YEARS:
    one = clean[clean["year"] == year].set_index("iso_code")["solar_share_elec"]
    world[f"s{year}"] = world[KEY].map(one)
    counts = {k: int(world[k].isin(one.index).sum()) for k in ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]}
    print(year, "countries in data:", len(one), "| map units by key:", counts)

focus = countries.iloc[(91 - 1) % 217]
row = world[world[KEY] == focus["iso3"]].iloc[0]
print(focus["country"], "2018:", row["s2018"], "2023:", row["s2023"])
print("Units with 2023 but not 2018:", world[world["s2018"].isna() & world["s2023"].notna()]["ADMIN"].tolist())
print("Units with 2018 but not 2023:", world[world["s2018"].notna() & world["s2023"].isna()]["ADMIN"].tolist())
for year in YEARS:
    classes = pd.cut(world[f"s{year}"], BINS, right=False).value_counts(sort=False)
    print(year, "median", round(world[f"s{year}"].median(), 3), "max", world[f"s{year}"].max(), classes.tolist())

# Two maps, one shared colour scale
cmap = plt.get_cmap("YlOrRd")
norm = BoundaryNorm(BINS, cmap.N)
land = world[world["ADMIN"] != "Antarctica"].to_crs("EPSG:8857")
fig, axes = plt.subplots(1, 2, figsize=(17, 6), layout="constrained")
for ax, year in zip(axes, YEARS):
    col = f"s{year}"
    land[land[col].isna()].plot(ax=ax, color=GREY, edgecolor="white", linewidth=0.3)
    land[land[col].notna()].plot(ax=ax, column=col, cmap=cmap, norm=norm, edgecolor="#555555", linewidth=0.3)
    ax.set_title(f"{year} ({land[col].notna().sum()} map units with a value)")
    ax.set_axis_off()
axes[0].legend(handles=[Patch(color=GREY, label="No data")], loc="lower left")
bar = fig.colorbar(ScalarMappable(norm=norm, cmap=cmap), ax=axes, orientation="horizontal",
                   shrink=0.5, pad=0.04, spacing="uniform")
bar.set_label("Solar share of electricity (%), same scale for both years")
fig.suptitle("Solar share of electricity, 2018 and 2023\n"
             "Source: Our World in Data | Projection: Equal Earth (EPSG:8857)")
fig.savefig(FIGURES / "w1_solar_share_2018_2023.svg", bbox_inches="tight")
