# SkyWise Transfer Guide — Training Compliance Dashboard

**Purpose:** This guide explains how to move the Training Compliance Dashboard from a local Python script into Airbus SkyWise (Palantir Foundry) and, alternatively, into Google Workspace.

**Author:** Kai, Systems Guide  
**Date:** 2026-04-09

---

## Part A: Uploading Data to SkyWise / Foundry

### A1. Manual Upload via Data Catalog

Palantir Foundry does not read local files. All data must live as **Foundry datasets**. To upload your source Excel file:

1. **Open SkyWise** and navigate to your project folder (e.g., `/Training Compliance/`).
2. Click **New** > **Import Dataset** (or **Upload Dataset** depending on your Foundry version).
3. Drag and drop `Completed trainings.xlsx` into the upload dialog.
4. Foundry will parse the Excel file and create a tabular dataset. Verify the columns:
   - `User Last Name`, `User First Name`, `Training Title`, `Training Record Completion Date`, `Corp ID`, `User Email`, `Siglum`
5. Name the dataset clearly: `completed_trainings_raw`
6. Click **Save**.

> **Tip:** If you also have a separate "Training per roles" file, upload it the same way as `training_per_roles_raw`.

### A2. Automated Sync via Data Connection

If the source Excel is updated regularly (e.g., exported from an LMS), you can automate the import:

1. Go to **Data Connection** in your SkyWise project.
2. Create a new **Source** — choose the connector that matches where the file lives:
   - **SFTP** if it is on a shared drive
   - **S3** if it is in an AWS bucket
   - **SharePoint / OneDrive** if it is on Microsoft 365
3. Configure the sync schedule (daily, weekly, etc.).
4. Map the imported file to a Foundry dataset path, e.g., `/Training Compliance/Data/completed_trainings_raw`.
5. Each time the source file changes, Foundry will re-import and trigger any downstream transforms automatically.

### A3. Recommended Folder Structure

Organize your Foundry project like this:

```
/Training Compliance/
├── Data/
│   ├── completed_trainings_raw        ← uploaded Excel
│   └── training_per_roles_raw         ← (if applicable)
├── Transforms/
│   └── training_dashboard_repo/       ← Code Repository
├── Output/
│   ├── key_roles_dashboard            ← output dataset
│   ├── employee_training_status       ← output dataset
│   └── compliance_summary             ← output dataset
└── Dashboards/
    └── Training Compliance Dashboard  ← Contour / Workshop
```

---

## Part B: Adapting the Python Script for Foundry

### B1. Key Differences: Local Python vs. Foundry Transforms

| Aspect | Local Script (`build_dashboard.py`) | Foundry Transform |
|--------|-------------------------------------|-------------------|
| **Reading data** | `pd.read_excel('file.xlsx')` | `Input("/path/to/dataset")` via decorator |
| **Writing output** | `wb.save('output.xlsx')` | `Output("/path/to/dataset")` via decorator |
| **Execution** | Run manually: `python build_dashboard.py` | Foundry builds and runs automatically |
| **Function structure** | Top-level script, runs sequentially | Each output = one function with `@transform_df` decorator |
| **pandas** | Available | Available (same API) |
| **openpyxl / Excel styling** | Used for formatting | **Not applicable** — Foundry outputs tabular datasets, not Excel files. Styling is done in Contour/Workshop. |
| **Dependencies** | pip install | Declared in `meta.yml` (pandas is built-in) |

### B2. Before / After Comparison

**BEFORE (local):**

```python
import pandas as pd

completed = pd.read_excel('Completed trainings.xlsx')
# ... processing logic ...
wb.save('Training Compliance Dashboard.xlsx')
```

**AFTER (Foundry):**

```python
from transforms.api import transform_df, Input, Output
import pandas as pd

@transform_df(
    Output("/Training Compliance/Output/key_roles_dashboard"),
    completions=Input("/Training Compliance/Data/completed_trainings_raw"),
)
def build_key_roles(completions):
    # completions is already a pandas DataFrame
    # ... same processing logic ...
    return key_roles_df  # Foundry writes this DataFrame as a dataset
```

Key points:
- The `@transform_df` decorator replaces all file I/O.
- The `completions` parameter is automatically loaded as a pandas DataFrame.
- You return a DataFrame and Foundry persists it as a dataset.
- No openpyxl, no Excel formatting — just clean tabular data.

### B3. Step-by-Step Migration

#### Step 1: Create a Code Repository

1. In your SkyWise project, go to **Code Repositories**.
2. Click **New Repository** > **Python Transforms**.
3. Name it `training-dashboard-transforms`.
4. Foundry creates a boilerplate project with `transforms-python/src/myproject/`.

#### Step 2: Add the Transform File

1. Inside the repository, navigate to `src/myproject/`.
2. Create a new file: `pipeline.py` (or replace the default example file).
3. Paste the adapted code from `build_dashboard_foundry.py` (Deliverable 2).

#### Step 3: Configure Input Paths

In the pasted code, update the `Input()` paths to match your actual dataset locations:

```python
completions=Input("/Training Compliance/Data/completed_trainings_raw")
```

Replace `/Training Compliance/Data/completed_trainings_raw` with the exact Foundry path to your uploaded dataset. You can find this by navigating to the dataset in Foundry and copying the **Resource Identifier** (RID) or path.

#### Step 4: Verify Dependencies

In `meta.yml` (at the root of the repository), ensure pandas is listed. It is usually included by default. You do **not** need openpyxl or xlsxwriter.

```yaml
language: python
condaEnvironment: default
```

#### Step 5: Build and Run

1. Click **Build** in the repository toolbar (or **Commit & Build**).
2. Foundry will execute each `@transform_df` function.
3. Three output datasets will appear:
   - `key_roles_dashboard`
   - `employee_training_status`
   - `compliance_summary`
4. Click on any output dataset to preview its contents.

#### Step 6: Set Up Automatic Rebuilds

By default, when the input dataset (`completed_trainings_raw`) is updated, Foundry will mark the downstream transforms as "stale." You can:
- **Manual:** Click "Build" to refresh.
- **Scheduled:** Set a build schedule (e.g., daily at 06:00) in the repository settings.
- **Automatic:** Enable "Build on input change" so any update to the source data triggers a rebuild.

---

## Part C: Building the Dashboard in SkyWise

Once the three output datasets exist, you have three options for visualization.

### Option 1: Contour (Recommended for this use case)

**Contour** is Foundry's drag-and-drop dashboarding tool. It is the best fit here because the dashboard is primarily tabular data with conditional coloring.

How to set it up:

1. Go to **New** > **Contour Analysis**.
2. Add the `key_roles_dashboard` dataset as a data source.
3. Create a **Table** card — Contour will display all columns.
4. Add **conditional formatting**:
   - Green for cells containing "YES"
   - Red for cells containing "MISSING [M]"
   - Orange for cells containing "MISSING [HR]"
   - Yellow for cells containing "MISSING [R]"
5. Add a second tab or card for `employee_training_status` — same approach.
6. Add a third card for `compliance_summary` — use a **KPI card** for the compliance percentages and a **bar chart** for training completion rates.
7. Save and share the Contour analysis with your team.

**Pros:** Fast to build, no code needed, looks professional.  
**Cons:** Limited interactivity compared to Workshop.

### Option 2: Workshop (Best for interactive apps)

**Workshop** lets you build a full interactive application.

1. Create a new **Workshop Module**.
2. Connect it to all three output datasets.
3. Add **filter widgets**: dropdown for Role, Department (Siglum), Person Name.
4. Add a **table widget** that filters dynamically based on selections.
5. Add **metric cards** showing compliance percentages.
6. Add a **chart widget** for training completion rates.

**Pros:** Highly interactive, filters, drill-downs, shareable as an app.  
**Cons:** Takes longer to build, may require Workshop configuration expertise.

### Option 3: Quiver (Quick pivot-table analysis)

**Quiver** is like Excel pivot tables inside Foundry.

1. Open `employee_training_status` in **Quiver**.
2. Drag fields to rows/columns/values.
3. For example: Rows = Siglum, Values = Count of MISSING per training.
4. Quick way to explore data, but not a polished dashboard.

**Pros:** Fastest to explore, familiar pivot-table UX.  
**Cons:** Not suitable as a shareable dashboard — more of an ad-hoc analysis tool.

### Recommendation

**Start with Contour.** It gives you a polished, shareable dashboard in under an hour. If your team later wants interactive filters (e.g., "show me only KITT people who are missing mandatory trainings"), upgrade to Workshop.

---

## Part D: Google Workspace Alternative

If SkyWise is not available or not practical for your team, Google Workspace is a viable alternative.

### D1. Upload to Google Drive

1. Upload `Training Compliance Dashboard.xlsx` (the output from the local Python script) to Google Drive.
2. Right-click > **Open with Google Sheets**.
3. Google Sheets will import all three sheets (Key Roles Dashboard, Employee Training Status, Summary).

### D2. Using Google Sheets Natively

If you want to replicate the logic in Google Sheets instead of running Python:

- **VLOOKUP / INDEX-MATCH:** Cross-reference employee names against training completions.
- **Conditional formatting:** Set rules to color cells red/orange/yellow/green based on content ("MISSING [M]", "MISSING [HR]", etc.).
- **Pivot tables:** Insert > Pivot Table on the Employee Training Status sheet to aggregate compliance by department.
- **COUNTIF formulas:** Calculate completion rates per training.

Example conditional formatting rule:
- Select the training columns > Format > Conditional formatting
- Rule: "Text contains" > `MISSING [M]` > Background color: Red
- Rule: "Text contains" > `YES` > Background color: Green

### D3. Limitations vs. SkyWise

| Feature | Google Sheets | SkyWise |
|---------|--------------|---------|
| Automatic refresh when new data arrives | Manual re-upload or Apps Script | Automatic pipeline rebuild |
| Data security / access control | Google Workspace ACLs | Foundry's role-based access (Airbus-approved) |
| Scale | Slows down beyond ~50,000 rows | Handles millions of rows |
| Airbus data governance compliance | May not be approved for sensitive data | Fully approved platform |
| Collaboration | Good (real-time editing) | Good (shared dashboards) |
| Offline access | Limited | No |
| Cost | Included in Google Workspace license | Included in SkyWise license |

**Bottom line:** Google Sheets works fine for a small team viewing the output Excel. But for production use within Airbus, SkyWise is the correct platform because it handles data governance, automatic refresh, and scales properly.

---

## Part E: Keeping Data in Sync

### Local Workflow (current)

1. Export the latest `Completed trainings.xlsx` from the LMS.
2. Place it in the `Teams inbox/` folder.
3. Run `python build_dashboard.py`.
4. Open the output Excel and review.

**Effort:** Manual, every time new data arrives.

### SkyWise Workflow (recommended)

1. Upload the updated `Completed trainings.xlsx` to the Foundry dataset (or let Data Connection auto-sync it).
2. The transform pipeline detects the input change and rebuilds automatically (if configured).
3. The Contour / Workshop dashboard reflects the new data immediately.

**Effort:** Upload once, everything else is automatic. If Data Connection is set up, even the upload is automatic.

### Google Sheets Workflow

1. Re-run the Python script locally with the new data.
2. Upload the new output Excel to Google Drive (overwriting the old one).
3. Or: Use Google Apps Script to automate the re-upload.

**Effort:** Still mostly manual. Apps Script can help but requires development.

### Comparison

| Step | Local | SkyWise | Google Sheets |
|------|-------|---------|---------------|
| Get new data | Manual export | Auto-sync possible | Manual export |
| Process data | Run Python script | Automatic transform | Run Python + upload |
| View dashboard | Open Excel | Open Contour/Workshop | Open Google Sheet |
| Share with team | Email/Share file | Share link (always up-to-date) | Share link (manual update) |

---

## Quick-Start Checklist

- [ ] Upload `Completed trainings.xlsx` to SkyWise as a Foundry dataset
- [ ] Create a Code Repository in your SkyWise project
- [ ] Paste the code from `build_dashboard_foundry.py` into the repository
- [ ] Update the `Input()` paths to point to your uploaded dataset
- [ ] Build the repository — verify three output datasets appear
- [ ] Create a Contour analysis on the output datasets
- [ ] Add conditional formatting (green/red/orange/yellow)
- [ ] Share the Contour dashboard with your team
- [ ] (Optional) Set up Data Connection for automatic source data sync
- [ ] (Optional) Enable "Build on input change" for automatic pipeline refresh
