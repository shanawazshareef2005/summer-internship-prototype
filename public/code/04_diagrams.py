"""Step 4 - Draw the design diagrams (ER, DFD level 0/1, use case, sequence)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "diagrams")
os.makedirs(OUT, exist_ok=True)
RED, DARK, LIGHT = "#C8202F", "#222222", "#FBECEE"


def canvas(w, h, title):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(-2, w * 10 + 5); ax.set_ylim(0, h * 10); ax.axis("off")
    ax.set_title(title, fontsize=14, fontweight="bold", loc="left", color=DARK)
    return fig, ax


def box(ax, x, y, w, h, text, fc="white", ec=DARK, bold=False, size=9, rounded=True, ls="-"):
    style = "round,pad=0.3" if rounded else "square,pad=0.1"
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=style, fc=fc, ec=ec, lw=1.4, ls=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size,
            fontweight="bold" if bold else "normal", color=DARK)


def arrow(ax, x1, y1, x2, y2, label="", both=False, dashed=False):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="<|-|>" if both else "-|>", color=DARK, lw=1.2,
                                ls="--" if dashed else "-"))
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.2, label, ha="center", fontsize=8,
                color=RED, bbox=dict(fc="white", ec="none", pad=0.5))


def save(fig, name):
    fig.tight_layout(); fig.savefig(os.path.join(OUT, name), dpi=170); plt.close(fig)


def entity(ax, x, y, name, attrs, w=26):
    h = 4 + 3.2 * len(attrs)
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0", fc="white", ec=DARK, lw=1.4))
    ax.add_patch(FancyBboxPatch((x, y + h - 4), w, 4, boxstyle="square,pad=0", fc=RED, ec=DARK, lw=1.4))
    ax.text(x + w / 2, y + h - 2, name, ha="center", va="center", color="white", fontweight="bold")
    for i, a in enumerate(attrs):
        ax.text(x + 1.2, y + h - 6.2 - 3.2 * i, a, fontsize=8.5, va="center",
                fontweight="bold" if "PK" in a else "normal")
    return h


# ---------------- ER diagram ----------------
fig, ax = canvas(13, 7.5, "E-R Diagram - Operations Console Data Model")
entity(ax, 2, 40, "CLIENT", ["client_id (PK)", "client_type", "city"])
entity(ax, 50, 26, "PROJECT", ["project_id (PK)", "client_id (FK)", "lead_artist (FK)", "service",
                                "deliverables", "start_date", "deadline", "quoted_amount_usd"], w=30)
entity(ax, 102, 44, "ARTIST", ["artist_id (PK)", "role"])
entity(ax, 2, 4, "STAGE_LOG", ["project_id (FK)", "stage", "date"])
entity(ax, 102, 4, "INVOICE", ["invoice_id (PK)", "project_id (FK)", "invoice_date", "amount_usd", "paid_date"])
arrow(ax, 28, 48, 50, 48, "places  1 : N")
arrow(ax, 102, 50, 80, 50, "leads  1 : N")
arrow(ax, 50, 30, 28, 12, "has stages  1 : N")
arrow(ax, 80, 30, 102, 14, "billed by  1 : 1")
save(fig, "er_diagram.png")

# ---------------- DFD level 0 ----------------
fig, ax = canvas(12, 5.5, "Data Flow Diagram - Level 0 (Context)")
ax.add_patch(Ellipse((60, 27), 34, 20, fc=LIGHT, ec=RED, lw=2))
ax.text(60, 27, "0.0\nOperations\nConsole", ha="center", va="center", fontweight="bold")
box(ax, 2, 40, 24, 7, "Client Manager", rounded=False)
box(ax, 2, 8, 24, 7, "3D Artist", rounded=False)
box(ax, 94, 24, 24, 7, "Projects Director", rounded=False)
arrow(ax, 26, 43, 45, 33, "project briefs, deadlines")
arrow(ax, 26, 12, 45, 21, "stage updates")
arrow(ax, 77, 27, 94, 27, "KPIs, dashboard")
arrow(ax, 94, 30, 77, 32, "filters / queries")
save(fig, "dfd_level0.png")

# ---------------- DFD level 1 ----------------
fig, ax = canvas(13, 6, "Data Flow Diagram - Level 1")
procs = [(4, "1.0\nCollect raw\nexports"), (30, "2.0\nClean &\nvalidate"),
         (56, "3.0\nStructure &\nmerge"), (82, "4.0\nCompute\nKPIs"), (108, "5.0\nPresent in\nconsole")]
for x, t in procs:
    ax.add_patch(Ellipse((x + 9, 38), 19, 14, fc=LIGHT, ec=RED, lw=1.6))
    ax.text(x + 9, 38, t, ha="center", va="center", fontsize=8.5, fontweight="bold")
for i in range(4):
    arrow(ax, procs[i][0] + 18.5, 38, procs[i + 1][0] - 0.5, 38)
for x, t in [(4, "D1  Raw sheets / CSV"), (56, "D2  Clean project table"), (82, "D3  KPI summary")]:
    ax.plot([x, x + 22], [14, 14], color=DARK); ax.plot([x, x + 22], [8, 8], color=DARK)
    ax.text(x + 1, 11, t, va="center", fontsize=8.5)
arrow(ax, 15, 14, 13, 31, "read")
arrow(ax, 65, 31, 67, 14, "write")
arrow(ax, 91, 31, 93, 14, "write")
arrow(ax, 104, 14, 113, 31, "read")
box(ax, 104, 50, 26, 6, "Projects Director", rounded=False)
arrow(ax, 117, 45, 117, 50)
save(fig, "dfd_level1.png")

# ---------------- Use case ----------------
fig, ax = canvas(12, 7, "Use Case Diagram - Operations Console")
ax.add_patch(FancyBboxPatch((30, 3), 60, 62, boxstyle="square,pad=0", fc="none", ec=DARK, lw=1.4))
ax.text(60, 62, "Operations Console", ha="center", fontweight="bold")


def actor(x, y, name):
    ax.add_patch(plt.Circle((x, y + 9), 2, fc="white", ec=DARK, lw=1.4))
    ax.plot([x, x], [y + 7, y + 2], color=DARK); ax.plot([x - 3, x + 3], [y + 5.5, y + 5.5], color=DARK)
    ax.plot([x, x - 2.5], [y + 2, y - 2], color=DARK); ax.plot([x, x + 2.5], [y + 2, y - 2], color=DARK)
    ax.text(x, y - 5, name, ha="center", fontsize=9, fontweight="bold")


cases = ["View KPI overview", "Track project stage", "Update project stage", "Review revision rounds",
         "Check payment status", "Filter by service / artist", "Export monthly report"]
ys = [56, 48, 40, 32, 24, 16, 8]
for t, y in zip(cases, ys):
    ax.add_patch(Ellipse((60, y), 34, 6, fc=LIGHT, ec=RED, lw=1.3))
    ax.text(60, y, t, ha="center", va="center", fontsize=8.5)
actor(12, 44, "Projects Director"); actor(12, 12, "Client Manager"); actor(108, 30, "3D Artist")
for y in (56, 32, 24, 16, 8):
    ax.plot([16, 43], [50, y], color=DARK, lw=0.8)
for y in (48, 24):
    ax.plot([16, 43], [18, y], color=DARK, lw=0.8)
for y in (48, 40):
    ax.plot([104, 77], [36, y], color=DARK, lw=0.8)
save(fig, "use_case_diagram.png")

# ---------------- Sequence ----------------
fig, ax = canvas(13, 7, "Sequence Diagram - Viewing the KPI Overview")
parts = ["Projects Director", "Console UI", "Data Layer", "Cleaning Module", "KPI Engine"]
xs = [12, 40, 68, 96, 120]
for x, p in zip(xs, parts):
    box(ax, x - 11, 60, 22, 6, p, fc=LIGHT, ec=RED, bold=True, size=8.5)
    ax.plot([x, x], [5, 60], color="#888888", ls="--", lw=1)
msgs = [(0, 1, "1: open overview"), (1, 2, "2: request project data"), (2, 3, "3: clean raw exports"),
        (3, 2, "4: clean project table"), (2, 4, "5: compute KPIs"), (4, 1, "6: KPI values + charts"),
        (1, 0, "7: display dashboard"), (0, 1, "8: apply filter (service)"), (1, 4, "9: recompute for filter"),
        (4, 1, "10: filtered KPIs")]
for i, (a, b, t) in enumerate(msgs):
    y = 55 - i * 5
    arrow(ax, xs[a], y, xs[b], y, dashed=(xs[b] < xs[a]))
    ax.text((xs[a] + xs[b]) / 2, y + 0.8, t, ha="center", fontsize=8)
save(fig, "sequence_diagram.png")
print("diagrams saved to", OUT)
