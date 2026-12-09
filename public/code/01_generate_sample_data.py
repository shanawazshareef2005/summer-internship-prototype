"""
Step 1 - Generate a representative sample dataset for a 3D architectural
visualization studio (shaped on The Render Unit's workflow:
Project Brief -> White Card -> Draft Image -> Revisions -> Final Image).

Real client data was not shared, so this script creates sample records that
follow the same structure. A raw "export" is written with the kind of issues
seen in spreadsheet-based tracking (inconsistent names, blanks, duplicates),
so the cleaning step has real work to do.
"""
import os
import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "3. Dataset", "raw")
os.makedirs(OUT, exist_ok=True)

CLIENT_TYPES = ["Architect", "Interior Designer", "Developer", "Real Estate Firm",
                "Builder", "Product Manufacturer"]
CITIES = ["Chicago", "Los Angeles", "New York", "Dubai", "Other"]
SERVICES = {  # service: (base price USD per deliverable, base days, mean revisions)
    "Exterior Rendering": (450, 7, 1.3),
    "Interior Rendering": (400, 7, 1.7),
    "Architectural Animation": (2500, 14, 2.0),
    "VR/360 Tour": (1200, 10, 1.2),
    "Product Rendering": (250, 5, 1.0),
}
ARTISTS = [("A01", "3D Artist"), ("A02", "3D Artist"), ("A03", "3D Artist"),
           ("A04", "3D Artist"), ("A05", "3D Artist"), ("A06", "Senior 3D Artist"),
           ("A07", "Senior 3D Artist"), ("A08", "Animator")]

# ---------------- clients ----------------
n_clients = 45
clients = pd.DataFrame({
    "client_id": [f"C{i:03d}" for i in range(1, n_clients + 1)],
    "client_type": rng.choice(CLIENT_TYPES, n_clients, p=[.30, .20, .18, .15, .10, .07]),
    "city": rng.choice(CITIES, n_clients, p=[.30, .20, .22, .13, .15]),
})
clients.loc[rng.choice(n_clients, 4, replace=False), "city"] = None  # missing values

# ---------------- artists ----------------
artists = pd.DataFrame(ARTISTS, columns=["artist_id", "role"])

# ---------------- projects + stage log + invoices ----------------
n_projects = 220
start_days = rng.integers(0, 547, n_projects)  # Jan 2025 -> Jun 2026
base = pd.Timestamp("2025-01-01")
projects, stages, invoices = [], [], []
for i in range(n_projects):
    pid = f"P{i + 1:04d}"
    service = rng.choice(list(SERVICES), p=[.32, .30, .12, .10, .16])
    price, days, rev_mean = SERVICES[service]
    n_items = 1 if service in ("Architectural Animation", "VR/360 Tour") else int(rng.integers(2, 9))
    start = base + pd.Timedelta(days=int(start_days[i]))
    deadline = start + pd.Timedelta(days=days + int(rng.integers(0, 4)))
    artist = "A08" if service == "Architectural Animation" else rng.choice([a[0] for a in ARTISTS[:7]])
    revisions = int(rng.poisson(rev_mean))

    # stage timeline
    d = start
    stages.append((pid, "Project Brief", d))
    d += pd.Timedelta(days=int(rng.integers(1, 3)))
    stages.append((pid, "White Card", d))
    d += pd.Timedelta(days=int(rng.integers(2, max(3, days // 2))))
    stages.append((pid, "Draft Image", d))
    for r in range(revisions):
        d += pd.Timedelta(days=int(rng.integers(1, 3)))
        stages.append((pid, f"Revision {r + 1}", d))
    d += pd.Timedelta(days=int(rng.integers(1, 3)))
    finished = d <= pd.Timestamp("2026-06-30")
    if finished:
        stages.append((pid, "Final Image", d))

    amount = round(price * n_items * rng.uniform(0.9, 1.25), -1)
    projects.append({
        "project_id": pid,
        "client_id": rng.choice(clients.client_id),
        "service": service,
        "deliverables": n_items,
        "start_date": start.date(),
        "deadline": deadline.date(),
        "lead_artist": artist,
        "quoted_amount_usd": amount,
    })
    if finished:
        paid = rng.random() < 0.88
        invoices.append({
            "invoice_id": f"INV{i + 1:04d}",
            "project_id": pid,
            "invoice_date": d.date(),
            "amount_usd": amount,
            "paid_date": (d + pd.Timedelta(days=int(rng.integers(3, 35)))).date() if paid else None,
        })

projects = pd.DataFrame(projects)
stage_log = pd.DataFrame(stages, columns=["project_id", "stage", "date"])
invoices = pd.DataFrame(invoices)

# ---- make the raw export look like a real hand-maintained sheet ----
messy = rng.choice(len(projects), 30, replace=False)
projects.loc[messy[:15], "service"] = projects.loc[messy[:15], "service"].str.lower()
projects.loc[messy[15:], "service"] = "  " + projects.loc[messy[15:], "service"] + " "
projects = pd.concat([projects, projects.sample(6, random_state=SEED)])  # duplicate rows

clients.to_csv(os.path.join(OUT, "clients.csv"), index=False)
artists.to_csv(os.path.join(OUT, "artists.csv"), index=False)
projects.to_csv(os.path.join(OUT, "projects_raw.csv"), index=False)
stage_log.to_csv(os.path.join(OUT, "stage_log.csv"), index=False)
invoices.to_csv(os.path.join(OUT, "invoices.csv"), index=False)
print(f"clients={len(clients)} artists={len(artists)} projects(raw)={len(projects)} "
      f"stage_events={len(stage_log)} invoices={len(invoices)}")
