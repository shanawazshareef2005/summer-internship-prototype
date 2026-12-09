"""
Step 2 - Read, clean and structure the raw operations data into one tidy
project-level table that the operations console can read directly.
"""
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "3. Dataset", "raw")
CLEAN = os.path.join(HERE, "..", "3. Dataset", "clean")
os.makedirs(CLEAN, exist_ok=True)

clients = pd.read_csv(os.path.join(RAW, "clients.csv"))
artists = pd.read_csv(os.path.join(RAW, "artists.csv"))
projects = pd.read_csv(os.path.join(RAW, "projects_raw.csv"),
                       parse_dates=["start_date", "deadline"])
stages = pd.read_csv(os.path.join(RAW, "stage_log.csv"), parse_dates=["date"])
invoices = pd.read_csv(os.path.join(RAW, "invoices.csv"),
                       parse_dates=["invoice_date", "paid_date"])

report = {"raw_project_rows": len(projects)}

# 1. Standardise service names (casing / extra spaces)
projects["service"] = projects["service"].str.strip().str.title().str.replace("Vr/360", "VR/360")

# 2. Remove duplicate project rows
projects = projects.drop_duplicates(subset="project_id")
report["duplicates_removed"] = report["raw_project_rows"] - len(projects)

# 3. Fill missing client city
report["missing_city_filled"] = int(clients["city"].isna().sum())
clients["city"] = clients["city"].fillna("Unknown")

# 4. Derive stage-based measures from the stage log
pivot = stages[stages.stage.isin(["Project Brief", "Draft Image", "Final Image"])] \
    .pivot(index="project_id", columns="stage", values="date")
rev_count = stages[stages.stage.str.startswith("Revision")].groupby("project_id").size()

df = (projects
      .merge(clients, on="client_id", how="left")
      .merge(artists, left_on="lead_artist", right_on="artist_id", how="left")
      .drop(columns="artist_id")
      .merge(pivot, left_on="project_id", right_index=True, how="left")
      .merge(invoices[["project_id", "invoice_date", "paid_date"]], on="project_id", how="left"))
df["revisions"] = df["project_id"].map(rev_count).fillna(0).astype(int)
df["status"] = df["Final Image"].notna().map({True: "Delivered", False: "In Progress"})
df["turnaround_days"] = (df["Final Image"] - df["Project Brief"]).dt.days
df["on_time"] = (df["Final Image"] <= df["deadline"]).astype(object)
df.loc[df.status == "In Progress", "on_time"] = pd.NA
df["payment_status"] = "Not Invoiced"
df.loc[df.invoice_date.notna(), "payment_status"] = "Unpaid"
df.loc[df.paid_date.notna(), "payment_status"] = "Paid"
df["start_month"] = df["start_date"].dt.to_period("M").astype(str)
df = df.rename(columns={"Project Brief": "brief_date", "Draft Image": "draft_date",
                        "Final Image": "final_date"})

# 5. Basic validation checks
assert df.project_id.is_unique
assert (df.dropna(subset=["final_date"]).final_date >= df.dropna(subset=["final_date"]).brief_date).all()
report["clean_project_rows"] = len(df)

df.to_csv(os.path.join(CLEAN, "projects_clean.csv"), index=False)
pd.Series(report).to_csv(os.path.join(CLEAN, "cleaning_report.csv"), header=["value"])
print(pd.Series(report).to_string())
