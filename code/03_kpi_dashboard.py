"""
Step 3 - Compute the KPIs shown in the operations console and render the
charts / dashboard view.
"""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
CLEAN = os.path.join(HERE, "..", "3. Dataset", "clean")
OUT = os.path.join(HERE, "outputs")
os.makedirs(OUT, exist_ok=True)

RED, GREY, DARK = "#C8202F", "#9AA0A6", "#222222"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False})

df = pd.read_csv(os.path.join(CLEAN, "projects_clean.csv"),
                 parse_dates=["start_date", "deadline", "brief_date", "final_date"])
done = df[df.status == "Delivered"]

# ---------------- KPIs ----------------
kpi = {
    "Total projects": len(df),
    "Delivered projects": len(done),
    "Avg turnaround (days)": round(done.turnaround_days.mean(), 1),
    "On-time delivery (%)": round(100 * done.on_time.astype(float).mean(), 1),
    "Avg revisions per project": round(done.revisions.mean(), 2),
    "Revenue invoiced (USD)": int(df.loc[df.payment_status != "Not Invoiced", "quoted_amount_usd"].sum()),
    "Outstanding unpaid (USD)": int(df.loc[df.payment_status == "Unpaid", "quoted_amount_usd"].sum()),
}
pd.Series(kpi).to_csv(os.path.join(OUT, "kpi_summary.csv"), header=["value"])

by_service = done.groupby("service").agg(
    projects=("project_id", "count"),
    avg_turnaround=("turnaround_days", "mean"),
    avg_revisions=("revisions", "mean"),
    on_time_pct=("on_time", lambda s: 100 * s.astype(float).mean()),
    revenue=("quoted_amount_usd", "sum")).round(1).sort_values("revenue", ascending=False)
by_service.to_csv(os.path.join(OUT, "service_summary.csv"))

# revisions vs on-time (key insight)
rev_bucket = pd.cut(done.revisions, [-1, 0, 1, 2, 99], labels=["0", "1", "2", "3+"])
rev_ontime = (done.groupby(rev_bucket, observed=False).on_time
              .apply(lambda s: 100 * s.astype(float).mean()).round(1))
rev_ontime.to_csv(os.path.join(OUT, "revisions_vs_ontime.csv"), header=["on_time_pct"])

monthly = df.groupby("start_month").size()
workload = df[df.start_date >= "2026-01-01"].groupby("lead_artist").size().sort_values()


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), dpi=160)
    plt.close(fig)


# ---------------- individual charts ----------------
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.plot(monthly.index, monthly.values, color=RED, marker="o", lw=2)
ax.set_title("New projects per month", loc="left", fontweight="bold")
ax.tick_params(axis="x", rotation=60)
save(fig, "monthly_projects.png")

fig, ax = plt.subplots(figsize=(7, 3.6))
s = by_service.sort_values("avg_turnaround")
ax.barh(s.index, s.avg_turnaround, color=RED)
for y, v in enumerate(s.avg_turnaround):
    ax.text(v + 0.2, y, f"{v:.1f} d", va="center")
ax.set_title("Average turnaround by service (days)", loc="left", fontweight="bold")
save(fig, "turnaround_by_service.png")

fig, ax = plt.subplots(figsize=(6, 3.6))
ax.bar(rev_ontime.index.astype(str), rev_ontime.values, color=[GREY, GREY, RED, RED])
for x, v in enumerate(rev_ontime.values):
    ax.text(x, v + 1, f"{v:.0f}%", ha="center")
ax.set_xlabel("Revision rounds")
ax.set_ylabel("On-time %")
ax.set_ylim(0, 110)
ax.set_title("On-time delivery vs revision rounds", loc="left", fontweight="bold")
save(fig, "revisions_vs_ontime.png")

fig, ax = plt.subplots(figsize=(7, 3.6))
r = by_service.revenue.sort_values()
ax.barh(r.index, r.values / 1000, color=RED)
ax.set_xlabel("Revenue (USD thousands)")
ax.set_title("Revenue by service", loc="left", fontweight="bold")
save(fig, "revenue_by_service.png")

fig, ax = plt.subplots(figsize=(6, 3.6))
ax.bar(workload.index, workload.values, color=RED)
ax.set_title("Projects per artist (Jan-Jun 2026)", loc="left", fontweight="bold")
save(fig, "artist_workload.png")

# ---------------- console dashboard view ----------------
fig = plt.figure(figsize=(13, 7.5))
fig.suptitle("Operations Console - Overview (sample data)", x=0.02, ha="left",
             fontsize=15, fontweight="bold", color=DARK)
tiles = list(kpi.items())[1:6]
for i, (k, v) in enumerate(tiles):
    ax = fig.add_axes([0.02 + i * 0.196, 0.78, 0.18, 0.12])
    ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, color="#F4F4F4", transform=ax.transAxes))
    ax.text(0.06, 0.62, f"{v:,}" if isinstance(v, int) else v, fontsize=18,
            fontweight="bold", color=RED, transform=ax.transAxes)
    ax.text(0.06, 0.2, k, fontsize=9, color=DARK, transform=ax.transAxes)
ax1 = fig.add_axes([0.05, 0.42, 0.42, 0.28])
ax1.plot(range(len(monthly)), monthly.values, color=RED, marker="o")
ax1.set_xticks(range(0, len(monthly), 3), monthly.index[::3], rotation=30)
ax1.set_title("New projects per month", loc="left", fontweight="bold")
ax2 = fig.add_axes([0.62, 0.42, 0.35, 0.28])
ax2.barh(s.index, s.avg_turnaround, color=RED)
ax2.set_title("Avg turnaround by service (days)", loc="left", fontweight="bold")
ax3 = fig.add_axes([0.05, 0.06, 0.42, 0.26])
ax3.bar(rev_ontime.index.astype(str), rev_ontime.values, color=[GREY, GREY, RED, RED])
ax3.set_title("On-time % by revision rounds", loc="left", fontweight="bold")
ax4 = fig.add_axes([0.62, 0.06, 0.35, 0.26])
ax4.bar(workload.index, workload.values, color=RED)
ax4.set_title("Projects per artist (2026)", loc="left", fontweight="bold")
for a in (ax1, ax2, ax3, ax4):
    a.spines[["top", "right"]].set_visible(False)
fig.savefig(os.path.join(OUT, "dashboard_overview.png"), dpi=150)

print(pd.Series(kpi).to_string())
print("\nBy service:\n", by_service.to_string())
print("\nOn-time % by revisions:\n", rev_ontime.to_string())
