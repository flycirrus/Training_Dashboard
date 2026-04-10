"""
Training Compliance Dashboard Builder
======================================
Builds an Excel dashboard showing training compliance for SMS key roles
and all employees in the 1DOA SMS scope.

Source data:
  - Teams inbox/Completed trainings.xlsx   (completion records from LMS)
  - Teams inbox/Training per roles 1DOA SMS - ME2425574 - 5.1.xlsx (role requirements)

Output:
  - Renaldo inbox/Training Compliance Dashboard v2.xlsx

Author: Ravi (QA & Code Review)
Date:   2026-04-09
"""

import os
import pandas as pd
from datetime import datetime

# ---------------------------------------------------------------------------
# 1. CONFIGURATION  (edit these constants if roles/trainings change)
# ---------------------------------------------------------------------------

# Base directory — everything is relative to this
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)

# File paths
COMPLETIONS_FILE = os.path.join(PROJECT_DIR, "Teams inbox", "Completed trainings.xlsx")
OUTPUT_FILE = os.path.join(PROJECT_DIR, "Renaldo inbox", "Training Compliance Dashboard v2.xlsx")

# --- Canonical training names in LOGICAL ORDER ---
# This list determines the column order in the dashboard.
# Part 1 always comes before Part 2; grouped by category.
TRAINING_ORDER = [
    "SMS for SMS network part 1",
    "SMS for SMS network part 2",
    "SMS for SMS Officer",
    "SMS for SMS Officer Refresher",
    "SPC (visit)",
    "Onboarding - Aviation Safety",
    "Introduction to Airbus SMS",
    "SMS & me team talk (part I)",
    "SMS & me team talk (Part II)",
    "How to Identify Safety Events",
    "Just & Fair basics",
    "PPS part 1",
    "PPS part 2",
    "AW_Basic Continued Airworthiness",
    "AW_Occurrences and SARI writing",
    "Product liability awareness",
    "BMS:POM Representatives",
    "Influence without Authority",
    "OUR VISION for Aviation Safety",
]

# --- Mapping: canonical name -> substring(s) to match in LMS title ---
# Each value is a list of substrings that ALL must appear (case-insensitive).
# If a canonical training has no LMS equivalent, it maps to None.
TRAINING_MATCH_RULES = {
    "SMS for SMS network part 1":    [("network", "Part 1")],
    "SMS for SMS network part 2":    [("network", "Part 2")],
    "SMS for SMS Officer":           None,   # Not in completions data
    "SMS for SMS Officer Refresher": [("SMS for SMS Officers", "refresher")],
    "SPC (visit)":                   None,   # No LMS completions
    "Onboarding - Aviation Safety":  [("Onboarding Aviation Safety",)],
    "Introduction to Airbus SMS":    None,   # No LMS completions
    "SMS & me team talk (part I)":   [("SMS&Me Team Talk", "part I/II")],
    "SMS & me team talk (Part II)":  [("SMS&Me Team Talk", "part II/II")],
    "How to Identify Safety Events": [("How to Identify and Issue Safety Related Events",)],
    "Just & Fair basics":            [("Just & Fair Basics for Safety Reporting",)],
    "PPS part 1":                    [("Part 1 of 2",)],
    "PPS part 2":                    [("Part 2 of 2",)],
    "AW_Basic Continued Airworthiness": [("AW_BASIC AW Continued Airworthiness",)],
    "AW_Occurrences and SARI writing":  None,   # No LMS completions
    "Product liability awareness":   None,   # No LMS completions
    "BMS:POM Representatives":       None,   # No LMS completions
    "Influence without Authority":   None,   # No LMS completions
    "OUR VISION for Aviation Safety": [("OUR VISION for Aviation Safety",)],
}

# --- Role holders (from org chart / roles.png) ---
# Format: (Display Name, Role, First Name for matching, Last Name for matching)
KEY_ROLE_HOLDERS = [
    # SMS Officers
    ("Kevin DITTEL",       "Affiliate SMS Officer",          "Kevin",     "Dittel"),
    ("Aylin ÜNLÜ",         "Central SMS Officer DOA/POA",    "Aylin",     "Ünlü"),
    ("Christian TILLMANN",  "Functional SMS Officer",         "Christian", "Tillmann"),
    # Safety Representatives
    ("Cristina IRIMIE",    "Safety Rep (KITT-Design)",        "Cristina",  "Irimie"),
    ("Knut DENKLER",       "Safety Rep (KIDI-Design)",        "Knut",      "Denkler"),
    ("Peter SEITZ",        "Safety Rep (KISI-Stress)",        "Peter",     "Seitz"),
    ("Markus KLUG",        "Safety Rep (KITL-Test)",          "Markus",    "Klug"),
    ("Claus SCHNEIDER",    "Safety Rep (KITM-M&P)",           "Claus",     "Schneider"),
    ("Markus ANDRES",      "Safety Rep (KIDA-Weight)",        "Markus",    "Andres"),
    # Manager
    ("Andre WALTER",       "POA Responsible Manager",         "Andre",     "Walter"),
]

# --- Training requirements per role category ---
# M = Mandatory, HR = Highly Recommended, R = Recommended
# Only trainings that apply to a role are listed.
ROLE_REQUIREMENTS = {
    "SMS Officer": {
        "SMS for SMS network part 2":      "M",
        "SMS for SMS Officer":             "M",
        "BMS:POM Representatives":         "M",
        "SMS for SMS Officer Refresher":   "HR",
        "SPC (visit)":                     "HR",
        "How to Identify Safety Events":   "HR",
        "Just & Fair basics":              "HR",
        "AW_Basic Continued Airworthiness":"HR",
        "AW_Occurrences and SARI writing": "HR",
        "Product liability awareness":     "HR",
        "Influence without Authority":     "R",
    },
    "Safety Rep": {
        "SMS for SMS network part 1":      "M",
        "SMS for SMS network part 2":      "M",
        "SPC (visit)":                     "HR",
        "How to Identify Safety Events":   "HR",
        "Just & Fair basics":              "HR",
        "AW_Occurrences and SARI writing": "HR",
        "AW_Basic Continued Airworthiness":"R",
        "Product liability awareness":     "R",
        "Influence without Authority":     "R",
    },
    "Manager": {
        "SPC (visit)":                     "HR",
        "Onboarding - Aviation Safety":    "HR",
        "SMS & me team talk (part I)":     "HR",
        "SMS & me team talk (Part II)":    "HR",
        "How to Identify Safety Events":   "HR",
        "Just & Fair basics":              "HR",
        "OUR VISION for Aviation Safety":  "HR",
        "AW_Basic Continued Airworthiness":"R",
        "AW_Occurrences and SARI writing": "R",
        "Product liability awareness":     "R",
    },
    "Employee": {
        "SPC (visit)":                     "HR",
        "Onboarding - Aviation Safety":    "HR",
        "SMS & me team talk (part I)":     "HR",
        "SMS & me team talk (Part II)":    "HR",
        "How to Identify Safety Events":   "HR",
        "Just & Fair basics":              "HR",
        "OUR VISION for Aviation Safety":  "HR",
        "Product liability awareness":     "R",
    },
}

# Employee trainings in order (subset of TRAINING_ORDER that applies to employees)
EMPLOYEE_TRAININGS = [t for t in TRAINING_ORDER if t in ROLE_REQUIREMENTS["Employee"]]


# ---------------------------------------------------------------------------
# 2. DATA LOADING
# ---------------------------------------------------------------------------

def load_completions(filepath):
    """Load and clean the completed trainings data from the LMS export."""
    df = pd.read_excel(filepath)
    # Standardise column names
    df.columns = df.columns.str.strip()
    # Keep only completed/equivalent records (drop "Exempt" if any)
    df = df[df["Training Record Status"].isin(["Completed", "Completed (Equivalent)"])].copy()
    # Parse dates
    df["Training Record Completion Date"] = pd.to_datetime(
        df["Training Record Completion Date"], errors="coerce"
    )
    print(f"  Loaded {len(df):,} completion records from LMS export.")
    return df


# ---------------------------------------------------------------------------
# 3. TRAINING NAME MATCHING
# ---------------------------------------------------------------------------

def match_training(lms_title, canonical_name):
    """
    Check whether an LMS training title matches a canonical training name.
    Returns True if ALL required substrings are found (case-insensitive).
    """
    rules = TRAINING_MATCH_RULES.get(canonical_name)
    if rules is None:
        return False  # No completions exist for this training
    title_lower = lms_title.lower()
    for substring_group in rules:
        if all(s.lower() in title_lower for s in substring_group):
            return True
    return False


def find_completion(df, first_name, last_name, canonical_training):
    """
    Look up whether a person has completed a specific training.
    Returns (True, completion_date_str) or (False, None).
    """
    # Filter to this person (exact match on first + last name)
    person = df[
        (df["User First Name"] == first_name) &
        (df["User Last Name"] == last_name)
    ]
    if person.empty:
        return False, None

    for _, row in person.iterrows():
        if match_training(row["Training Title"], canonical_training):
            date = row["Training Record Completion Date"]
            date_str = date.strftime("%Y-%m-%d") if pd.notna(date) else "Yes"
            return True, date_str
    return False, None


# ---------------------------------------------------------------------------
# 4. DASHBOARD BUILDERS
# ---------------------------------------------------------------------------

def get_role_category(role_str):
    """Map a specific role title to its requirement category."""
    role_lower = role_str.lower()
    if "sms officer" in role_lower:
        return "SMS Officer"
    elif "safety rep" in role_lower:
        return "Safety Rep"
    elif "manager" in role_lower:
        return "Manager"
    else:
        return "Employee"


def build_key_roles_sheet(completions_df):
    """
    Build the Key Roles Dashboard sheet.
    Rows = key role holders, Columns = trainings in logical order.
    Cell values show completion status with requirement level.
    """
    print("\n  Building Key Roles Dashboard...")
    rows = []

    for display_name, role, first, last in KEY_ROLE_HOLDERS:
        role_cat = get_role_category(role)
        reqs = ROLE_REQUIREMENTS.get(role_cat, {})

        row = {"Name": display_name, "Role": role}
        completed_count = 0
        required_count = 0

        for training in TRAINING_ORDER:
            req_level = reqs.get(training)
            if req_level is None:
                # This training is not required for this role
                row[training] = "\u2014"  # em-dash
                continue

            required_count += 1
            done, date_str = find_completion(completions_df, first, last, training)

            if done:
                row[training] = f"YES ({date_str})"
                completed_count += 1
            else:
                row[training] = f"MISSING [{req_level}]"

        row["Completed"] = completed_count
        row["Required"] = required_count
        pct = (completed_count / required_count * 100) if required_count > 0 else 0
        row["Compliance %"] = round(pct, 1)
        rows.append(row)

    # Build DataFrame with columns in the correct order
    columns = ["Name", "Role"] + TRAINING_ORDER + ["Completed", "Required", "Compliance %"]
    df = pd.DataFrame(rows, columns=columns)

    # Print summary
    for _, r in df.iterrows():
        print(f"    {r['Name']:25s} {r['Role']:35s} {r['Completed']}/{r['Required']} ({r['Compliance %']}%)")

    return df


def build_employee_sheet(completions_df):
    """
    Build the Employee Training Status sheet.
    One row per unique employee in the completions data.
    Shows completion for employee-level trainings only.
    """
    print("\n  Building Employee Training Status...")

    # Get unique employees
    employees = (
        completions_df
        .groupby(["Corp ID", "User First Name", "User Last Name", "User Email", "Siglum"])
        .size()
        .reset_index(name="_count")
        .drop(columns=["_count"])
    )
    employees = employees.sort_values(["User Last Name", "User First Name"]).reset_index(drop=True)
    print(f"    {len(employees):,} unique employees found.")

    rows = []
    for _, emp in employees.iterrows():
        first = emp["User First Name"]
        last = emp["User Last Name"]

        row = {
            "Corp ID": emp["Corp ID"],
            "First Name": first,
            "Last Name": last,
            "Email": emp["User Email"],
            "Siglum": emp["Siglum"],
        }

        completed_count = 0
        required_count = len(EMPLOYEE_TRAININGS)

        for training in EMPLOYEE_TRAININGS:
            done, date_str = find_completion(completions_df, first, last, training)
            if done:
                row[training] = f"YES ({date_str})"
                completed_count += 1
            else:
                row[training] = "MISSING"

        row["Completed"] = completed_count
        row["Required"] = required_count
        pct = (completed_count / required_count * 100) if required_count > 0 else 0
        row["Compliance %"] = round(pct, 1)
        rows.append(row)

    columns = (
        ["Corp ID", "First Name", "Last Name", "Email", "Siglum"]
        + EMPLOYEE_TRAININGS
        + ["Completed", "Required", "Compliance %"]
    )
    df = pd.DataFrame(rows, columns=columns)

    # Print summary stats
    avg_compliance = df["Compliance %"].mean()
    fully_compliant = (df["Compliance %"] == 100).sum()
    print(f"    Average compliance: {avg_compliance:.1f}%")
    print(f"    Fully compliant: {fully_compliant} / {len(df)}")

    return df


def build_summary_sheet(key_roles_df, employee_df):
    """Build the Summary sheet with overall statistics."""
    print("\n  Building Summary sheet...")

    lines = []
    lines.append(("Training Compliance Dashboard - Summary", "", "", ""))
    lines.append(("", "", "", ""))
    lines.append(("Generated:", datetime.now().strftime("%Y-%m-%d %H:%M"), "", ""))
    lines.append(("", "", "", ""))

    # --- Key Roles ---
    lines.append(("KEY ROLES COMPLIANCE", "", "", ""))
    lines.append(("Total Key Role Holders:", len(key_roles_df), "", ""))
    kr_avg = key_roles_df["Compliance %"].mean()
    lines.append(("Average Compliance:", f"{kr_avg:.1f}%", "", ""))
    kr_full = (key_roles_df["Compliance %"] == 100).sum()
    lines.append(("Fully Compliant:", kr_full, "", ""))
    lines.append(("", "", "", ""))

    # Breakdown by role category
    lines.append(("Role", "Completed", "Required", "Compliance %"))
    for _, r in key_roles_df.iterrows():
        lines.append((
            f"{r['Name']} ({r['Role']})",
            r["Completed"],
            r["Required"],
            f"{r['Compliance %']}%",
        ))
    lines.append(("", "", "", ""))

    # --- Employees ---
    lines.append(("EMPLOYEE COMPLIANCE", "", "", ""))
    lines.append(("Total Employees:", len(employee_df), "", ""))
    emp_avg = employee_df["Compliance %"].mean()
    lines.append(("Average Compliance:", f"{emp_avg:.1f}%", "", ""))
    emp_full = (employee_df["Compliance %"] == 100).sum()
    lines.append(("Fully Compliant:", emp_full, "", ""))
    lines.append(("", "", "", ""))

    # Per-training compliance
    lines.append(("TRAINING-LEVEL COMPLIANCE (Employees)", "", "", ""))
    lines.append(("Training", "Completed", "Total", "Rate"))
    for t in EMPLOYEE_TRAININGS:
        done = (employee_df[t] != "MISSING").sum()
        total = len(employee_df)
        rate = done / total * 100 if total > 0 else 0
        lines.append((t, done, total, f"{rate:.1f}%"))

    summary_df = pd.DataFrame(lines, columns=["Col1", "Col2", "Col3", "Col4"])
    return summary_df


# ---------------------------------------------------------------------------
# 5. EXCEL FORMATTING
# ---------------------------------------------------------------------------

def style_excel(writer, key_roles_df, employee_df, summary_df):
    """Apply formatting to the Excel output."""
    # Access the workbook
    workbook = writer.book

    # --- Colour formats ---
    green_fmt = workbook.add_format({"bg_color": "#C6EFCE", "font_color": "#006100"})
    red_fmt = workbook.add_format({"bg_color": "#FFC7CE", "font_color": "#9C0006"})
    yellow_fmt = workbook.add_format({"bg_color": "#FFEB9C", "font_color": "#9C6500"})
    grey_fmt = workbook.add_format({"bg_color": "#F2F2F2", "font_color": "#808080"})
    header_fmt = workbook.add_format({
        "bold": True, "bg_color": "#003366", "font_color": "white",
        "text_wrap": True, "valign": "vcenter", "border": 1
    })
    pct_fmt = workbook.add_format({"num_format": "0.0%"})

    # --- Key Roles sheet ---
    ws1 = writer.sheets["Key Roles Dashboard"]
    # Set column widths
    ws1.set_column(0, 0, 22)   # Name
    ws1.set_column(1, 1, 30)   # Role
    n_trainings = len(TRAINING_ORDER)
    ws1.set_column(2, 2 + n_trainings - 1, 18)  # Training columns
    ws1.set_column(2 + n_trainings, 2 + n_trainings + 2, 12)  # Stats columns

    # Write headers manually
    for col_idx, col_name in enumerate(key_roles_df.columns):
        ws1.write(0, col_idx, col_name, header_fmt)

    # Conditional formatting on training cells
    for row_idx in range(len(key_roles_df)):
        for col_idx in range(2, 2 + n_trainings):
            val = key_roles_df.iloc[row_idx, col_idx]
            if isinstance(val, str):
                if val.startswith("YES"):
                    ws1.write(row_idx + 1, col_idx, val, green_fmt)
                elif "MISSING [M]" in val:
                    ws1.write(row_idx + 1, col_idx, val, red_fmt)
                elif "MISSING [HR]" in val:
                    ws1.write(row_idx + 1, col_idx, val, yellow_fmt)
                elif "MISSING [R]" in val:
                    ws1.write(row_idx + 1, col_idx, val, yellow_fmt)
                elif val == "\u2014":
                    ws1.write(row_idx + 1, col_idx, val, grey_fmt)

    ws1.set_row(0, 40)  # Header row height
    ws1.freeze_panes(1, 2)  # Freeze Name + Role columns

    # --- Employee sheet ---
    ws2 = writer.sheets["Employee Training Status"]
    ws2.set_column(0, 0, 10)   # Corp ID
    ws2.set_column(1, 1, 15)   # First Name
    ws2.set_column(2, 2, 18)   # Last Name
    ws2.set_column(3, 3, 35)   # Email
    ws2.set_column(4, 4, 12)   # Siglum
    n_emp_trainings = len(EMPLOYEE_TRAININGS)
    ws2.set_column(5, 5 + n_emp_trainings - 1, 18)
    ws2.set_column(5 + n_emp_trainings, 5 + n_emp_trainings + 2, 12)

    for col_idx, col_name in enumerate(employee_df.columns):
        ws2.write(0, col_idx, col_name, header_fmt)

    ws2.set_row(0, 40)
    ws2.freeze_panes(1, 5)

    # Conditional formatting for employee training cells
    for row_idx in range(len(employee_df)):
        for col_idx in range(5, 5 + n_emp_trainings):
            val = employee_df.iloc[row_idx, col_idx]
            if isinstance(val, str):
                if val.startswith("YES"):
                    ws2.write(row_idx + 1, col_idx, val, green_fmt)
                elif val == "MISSING":
                    ws2.write(row_idx + 1, col_idx, val, red_fmt)

    # --- Summary sheet ---
    ws3 = writer.sheets["Summary"]
    ws3.set_column(0, 0, 45)
    ws3.set_column(1, 3, 15)


# ---------------------------------------------------------------------------
# 6. MAIN
# ---------------------------------------------------------------------------

def main():
    print("=" * 60)
    print("Training Compliance Dashboard Builder")
    print("=" * 60)

    # Load data
    print("\n[1/4] Loading completion records...")
    completions = load_completions(COMPLETIONS_FILE)

    # Build sheets
    print("\n[2/4] Building dashboard sheets...")
    key_roles_df = build_key_roles_sheet(completions)
    employee_df = build_employee_sheet(completions)
    summary_df = build_summary_sheet(key_roles_df, employee_df)

    # Write to Excel
    print("\n[3/4] Writing Excel file...")
    with pd.ExcelWriter(OUTPUT_FILE, engine="xlsxwriter") as writer:
        key_roles_df.to_excel(writer, sheet_name="Key Roles Dashboard", index=False, startrow=1, header=False)
        employee_df.to_excel(writer, sheet_name="Employee Training Status", index=False, startrow=1, header=False)
        summary_df.to_excel(writer, sheet_name="Summary", index=False, header=False)

        # Apply formatting
        style_excel(writer, key_roles_df, employee_df, summary_df)

    print(f"\n[4/4] Dashboard saved to:\n  {OUTPUT_FILE}")
    print("\nDone!")


if __name__ == "__main__":
    main()
