"""ECO346 Lab Exam, Q14, change D1 - FA24-BED-091.
Food insecurity with a stricter threshold (fies_raw >= 5) beside the
Assignment 4 map (fies_raw >= 4), both with five Fisher-Jenks classes."""
import io
import urllib.request
import warnings
from pathlib import Path

import geopandas as gpd
import mapclassify
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FIGURES = Path(__file__).resolve().parent.parent / "figures"
FIGURES.mkdir(exist_ok=True)
CRS = "+proj=aea +lat_1=25 +lat_2=35 +lat_0=30 +lon_0=70 +datum=WGS84 +units=m"

warnings.filterwarnings("ignore", message=".*non conformant file extension.*")
hh = pd.read_csv(BASE + "pslm_hh_subset.csv")
codes = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")
gdf = gpd.read_file(io.BytesIO(urllib.request.urlopen(BASE + "geo/pak_districts_pslm2019.gpkg").read()))
valid = hh.dropna(subset=["fies_raw"])            # missing answers left out


def shares(cut):
    """Weighted % of households with fies_raw >= cut, by district."""
    w = valid["hhweight"]
    top = (w * (valid["fies_raw"] >= cut)).groupby(valid["dist_code"]).sum()
    return 100 * top / w.groupby(valid["dist_code"]).sum()


table = pd.DataFrame({"households": hh.groupby("dist_code").size()})
schemes = {}
for cut in (4, 5):
    table[f"share{cut}"] = shares(cut)
    schemes[cut] = mapclassify.FisherJenks(table[f"share{cut}"], k=5)
    table[f"class{cut}"] = schemes[cut].yb + 1
    print(f"fies_raw >= {cut}: min {table[f'share{cut}'].min():.2f}, breaks",
          [round(float(b), 2) for b in schemes[cut].bins], "counts", schemes[cut].counts.tolist())

focus_code = codes.iloc[(91 - 1) % 126]["dist_code"]
print(codes.iloc[(91 - 1) % 126]["pslm_name"], table.loc[focus_code].round(3).to_dict())
print("Focus households with score exactly 4:",
      int(((valid["dist_code"] == focus_code) & (valid["fies_raw"] == 4)).sum()))
move = table["class5"] - table["class4"]
print("Districts down / same / up:", (move < 0).sum(), (move == 0).sum(), (move > 0).sum())

gmap = gdf.merge(table, left_on="dist_code", right_index=True, how="left").to_crs(CRS)
none = gmap[gmap["share4"].isna()]
small = gmap[gmap["households"] < 50]
focus = gmap[gmap["dist_code"] == focus_code]
print("Not surveyed:", none["district"].tolist())
print("Fewer than 50 households:", small["district"].tolist())

colors = plt.get_cmap("YlOrRd")([0.08, 0.3, 0.52, 0.74, 0.95])
fig, axes = plt.subplots(1, 2, figsize=(17, 8.5), layout="constrained")
titles = {4: "Assignment 4: fies_raw >= 4", 5: "Lab change D1: fies_raw >= 5"}
for ax, cut in zip(axes, (4, 5)):
    gmap[gmap["share4"].notna()].plot(ax=ax, column=f"class{cut}", cmap=ListedColormap(colors),
                                      vmin=0.5, vmax=5.5, edgecolor="#555555", linewidth=0.3)
    none.plot(ax=ax, color="#bdbdbd", edgecolor="#555555", linewidth=0.4)
    small.plot(ax=ax, facecolor="none", edgecolor="black", hatch="////", linewidth=0.5)
    focus.boundary.plot(ax=ax, color="#08519c", linewidth=2)
    for _, r in none.iterrows():
        pt = r.geometry.representative_point()
        name = "AJK" if r["district"] == "Azad Jammu and Kashmir" else r["district"]
        dx, dy = {"Zhob": (-60000, 30000), "Musakhel": (15000, -30000)}.get(name, (0, 0))
        ax.annotate(f"{name}\nnot surveyed", (pt.x + dx, pt.y + dy), ha="center", va="center",
                    fontsize=7 if name in ("Gilgit-Baltistan", "AJK", "Chagai") else 5)
    edges = [table[f"share{cut}"].min()] + list(schemes[cut].bins)
    handles = [Patch(facecolor=c, edgecolor="#555555",
                     label=f"{i + 1}: {'>' if i else ''}{edges[i]:.2f} to {edges[i + 1]:.2f}%")
               for i, c in enumerate(colors)]
    handles += [Patch(facecolor="#bdbdbd", edgecolor="#555555", label="Not surveyed"),
                Patch(facecolor="white", edgecolor="black", hatch="////", label="Fewer than 50 households"),
                Patch(facecolor="none", edgecolor="#08519c", linewidth=2, label="Shikarpur (focus district)")]
    ax.legend(handles=handles, loc="upper left", fontsize=8, title="Fisher-Jenks class: % of households")
    ax.set_title(titles[cut])
    ax.set_axis_off()
fig.suptitle("Food-insecure households by district, Pakistan, 2019-20: two thresholds")
fig.supxlabel("Source: PSLM 2019-20 household data (course repository), weighted by hhweight. "
         "Projection: Albers equal-area (70E, parallels 25N and 35N).", fontsize=8)
fig.savefig(FIGURES / "d1_threshold_4_and_5.svg", bbox_inches="tight")
