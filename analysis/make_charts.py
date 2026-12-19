# Run from the repo root: python analysis/make_charts.py
# Reads the station results behind the 45-minute job access map and draws a ranked bar chart.
import re
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

colors = sns.color_palette("colorblind")
map_file = "visualizations/maps/station_job_access_by_cutoff.html"
popup_pattern = re.compile(
    r"<h4[^>]*>([^<]+)</h4>\s*<b>(Walking|Driving)[^<]*</b>\s*·\s*(\d+)-min cutoff<br><br>\s*"
    r"<b>Pre-cut accessible jobs:</b>\s*([\d,]+)<br>\s*"
    r"<b>Post-cut accessible jobs:</b>\s*([\d,]+)<br>\s*"
    r"<b>Jobs lost:</b>\s*(-?[\d,]+)<br>"
)


def read_station_results(map_file):
    """Pull the station popups out of the map file into one table."""
    text = open(map_file).read()
    rows = []
    for station, mode, cutoff, pre, post, lost in popup_pattern.findall(text):
        rows.append({
            "station": station,
            "mode": mode.lower(),
            "cutoff": int(cutoff),
            "jobs_pre_cut": float(pre.replace(",", "")),
            "jobs_post_cut": float(post.replace(",", "")),
            "jobs_lost": float(lost.replace(",", "")),
        })
    return pd.DataFrame(rows)


def plot_top_stations(results, out_path, n=10):
    """Ranked horizontal bars of the stations losing the most jobs at 45 minutes."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for ax, mode, color in zip(axes, ["driving", "walking"], [colors[0], colors[1]]):
        data = results[(results["mode"] == mode) & (results["cutoff"] == 45)]
        data = data.nlargest(n, "jobs_lost").sort_values("jobs_lost")
        ax.barh(data["station"], data["jobs_lost"], color=color)
        ax.set_title(f"{mode.capitalize()} to BART")
        ax.set_xlabel("Jobs no longer reachable within 45 minutes")
    sns.despine()
    fig.suptitle(f"The {n} BART stations that lose the most reachable jobs under the 2027 cuts")
    fig.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


results = read_station_results(map_file)
plot_top_stations(results, "visualizations/chart_top_station_losses.png")
