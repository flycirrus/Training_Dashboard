# =============================================================================
# Training Compliance Dashboard — Palantir Foundry / SkyWise Version
# =============================================================================
# This script is designed to run inside a Foundry Code Repository.
# It reads from Foundry datasets and outputs Foundry datasets.
#
# It is a REFERENCE TEMPLATE — it will NOT run locally. It is meant to be
# pasted into a Foundry Code Repository within your SkyWise project.
#
# HOW TO USE:
# 1. Upload "Completed trainings.xlsx" as a Foundry dataset
# 2. Create a new Code Repository in your SkyWise project
# 3. Paste this code into src/myproject/pipeline.py
# 4. Update the Input/Output paths below to match your Foundry project paths
# 5. Commit and Build — outputs will appear as three new datasets
# 6. Use Contour or Workshop to visualize the output datasets
#
# WHAT CHANGED FROM THE LOCAL VERSION:
# - Removed: openpyxl, xlsxwriter, all Excel formatting code
# - Removed: file reading (pd.read_excel) and file writing (wb.save)
# - Added: @transform_df decorators with Input() and Output()
# - Each "sheet" is now a separate output dataset (a separate function)
# - All constants and core logic remain IDENTICAL to the local version
# - Styling/colors are handled in Contour/Workshop, not in code
#
# FOUNDRY PATHS: Update these to match your project structure.
# Replace "/Training Compliance/" with your actual project folder path.
# =============================================================================

from transforms.api import transform_df, Input, Output
import pandas as pd

# =============================================================================
# CONSTANTS — Identical to the local version
# =============================================================================

# Key role holders: (first_name, last_name, role_label, role_type)
KEY_ROLES = [
    ("Kevin", "Dittel", "Affiliate SMS Officer", "SMS Officer"),
    ("Aylin", "Ünlü", "Central SMS Officer DOA/POA", "SMS Officer"),
    ("Christian", "Tillmann", "Functional SMS Officer", "SMS Officer"),
    ("Cristina", "Irimie", "Safety Representative (KITT-Design)", "Safety Rep"),
    ("Knut", "Denkler", "Safety Representative (KIDI-Design)", "Safety Rep"),
    ("Peter", "Seitz", "Safety Representative (KISI-Stress)", "Safety Rep"),
    ("Markus", "Klug", "Safety Representative (KITL-Test)", "Safety Rep"),
    ("Claus", "Schneider", "Safety Representative (KITM-M&P)", "Safety Rep"),
    ("Markus", "Andres", "Safety Representative (KIDA-Weight)", "Safety Rep"),
    ("Andre", "Walter", "POA Responsible Manager", "Manager"),
]

KEY_PEOPLE_SET = set((fn.lower(), ln.lower()) for fn, ln, _, _ in KEY_ROLES)

# Role-training requirements: what each role type must complete
# M = Mandatory, HR = Highly Recommended, R = Recommended
ROLE_REQUIREMENTS = {
    "SMS Officer": [
        ("SMS for SMS network part 2", "M"),
        ("SMS for SMS Officer", "M"),
        ("BMS:POM Representatives", "M"),
        ("SMS for SMS Officer Refresher", "HR"),
        ("SPC (visit)", "HR"),
        ("How to Identify Safety Events", "HR"),
        ("Just & Fair basics", "HR"),
        ("AW_Basic Continued Airworthiness", "HR"),
        ("AW_Occurrences and SARI writing", "HR"),
        ("Product liability awareness", "HR"),
        ("Influence without Authority", "R"),
    ],
    "Safety Rep": [
        ("SMS for SMS network part 1", "M"),
        ("SMS for SMS network part 2", "M"),
        ("SPC (visit)", "HR"),
        ("How to Identify Safety Events", "HR"),
        ("Just & Fair basics", "HR"),
        ("AW_Occurrences and SARI writing", "HR"),
        ("AW_Basic Continued Airworthiness", "R"),
        ("Product liability awareness", "R"),
        ("Influence without Authority", "R"),
    ],
    "Manager": [
        ("SPC (visit)", "HR"),
        ("Onboarding - Aviation Safety", "HR"),
        ("SMS & me team talk (part I)", "HR"),
        ("SMS & me team talk (Part II)", "HR"),
        ("How to Identify Safety Events", "HR"),
        ("Just & Fair basics", "HR"),
        ("OUR VISION for Aviation Safety", "HR"),
        ("AW_Basic Continued Airworthiness", "R"),
        ("AW_Occurrences and SARI writing", "R"),
        ("Product liability awareness", "R"),
    ],
    "Employee": [
        ("SPC (visit)", "HR"),
        ("Onboarding - Aviation Safety", "HR"),
        ("SMS & me team talk (part I)", "HR"),
        ("SMS & me team talk (Part II)", "HR"),
        ("How to Identify Safety Events", "HR"),
        ("Just & Fair basics", "HR"),
        ("OUR VISION for Aviation Safety", "HR"),
        ("Product liability awareness", "R"),
    ],
}


# =============================================================================
# CORE LOGIC FUNCTIONS — Identical to the local version
# =============================================================================

def classify_training(title_lower):
    """Map a training title (lowercased) to canonical training key(s).
    This function is identical to the local version.
    """
    results = []
    if "sms for sms network" in title_lower and "part 1" in title_lower:
        results.append("SMS for SMS network part 1")
    if "sms for sms network" in title_lower and "part 2" in title_lower:
        results.append("SMS for SMS network part 2")
    if "sms for sms officer" in title_lower and "refresher" not in title_lower:
        results.append("SMS for SMS Officer")
    if "sms for sms officer" in title_lower and "refresher" in title_lower:
        results.append("SMS for SMS Officer Refresher")
    if "onboarding aviation safety" in title_lower:
        results.append("Onboarding - Aviation Safety")
    if "sms&me team talk" in title_lower and "part i/ii" in title_lower:
        results.append("SMS & me team talk (part I)")
    if "sms&me team talk" in title_lower and "part ii/ii" in title_lower:
        results.append("SMS & me team talk (Part II)")
    if "how to identify and issue safety" in title_lower:
        results.append("How to Identify Safety Events")
    if "just & fair basics" in title_lower:
        results.append("Just & Fair basics")
    if "pps" in title_lower and "part 1" in title_lower:
        results.append("PPS part 1")
    if "part 2" in title_lower and "pps" in title_lower:
        results.append("PPS part 2")
    if "aw_basic aw continued airworthiness" in title_lower:
        results.append("AW_Basic Continued Airworthiness")
    if "our vision for aviation safety" in title_lower:
        results.append("OUR VISION for Aviation Safety")
    if "sms with airbus commercial suppliers" in title_lower:
        results.append("SMS with Airbus Commercial Suppliers: CASID")
    return results


def build_lookup_index(completed_df):
    """Build a dict: (fname_lower, lname_lower, training_key) -> latest completion date.
    This replaces the top-level loop in the local script.
    """
    person_training_dates = {}

    for _, row in completed_df.iterrows():
        fname = str(row['User First Name']).strip().lower()
        lname = str(row['User Last Name']).strip().lower()
        title = str(row['Training Title']).strip().lower()
        date = row['Training Record Completion Date']

        keys = classify_training(title)
        for k in keys:
            pk = (fname, lname, k)
            if pk not in person_training_dates or (
                pd.notna(date) and (
                    pd.isna(person_training_dates[pk]) or date > person_training_dates[pk]
                )
            ):
                person_training_dates[pk] = date

    return person_training_dates


def find_completion(person_training_dates, first_name, last_name, training_name):
    """Look up whether a person completed a specific training. Returns date string or None."""
    pk = (first_name.lower(), last_name.lower(), training_name)
    d = person_training_dates.get(pk)
    if d is None or pd.isna(d):
        return None
    if isinstance(d, pd.Timestamp):
        return d.strftime('%Y-%m-%d')
    return str(d)[:10]


def get_all_key_trainings():
    """Build the ordered list of unique training names across all key roles."""
    all_key_trainings = []
    seen = set()
    for role_type in ["SMS Officer", "Safety Rep", "Manager"]:
        for tname, level in ROLE_REQUIREMENTS[role_type]:
            if tname not in seen:
                all_key_trainings.append(tname)
                seen.add(tname)
    return all_key_trainings


# =============================================================================
# FOUNDRY TRANSFORM 1: Key Roles Dashboard
# =============================================================================
# This replaces "Sheet 1: Key Roles Dashboard" from the local script.
#
# FOUNDRY NOTES:
# - @transform_df tells Foundry this function produces a dataset.
# - Output(...) declares WHERE the output dataset will be stored.
# - Input(...) declares WHICH dataset to read as input.
# - The parameter name "completions" becomes the variable name inside the function.
# - Foundry automatically converts the input dataset into a pandas DataFrame.
# - You RETURN a pandas DataFrame, and Foundry writes it as a dataset.
# - UPDATE THE PATHS below to match your actual Foundry project location.
# =============================================================================

@transform_df(
    Output("/Training Compliance/Output/key_roles_dashboard"),
    completions=Input("/Training Compliance/Data/completed_trainings_raw"),
)
def build_key_roles_dashboard(completions):
    """
    Build the Key Roles Dashboard.
    One row per key role holder, one column per training.
    Cell values are either 'YES (YYYY-MM-DD)' or 'MISSING [M/HR/R]'.

    FOUNDRY: 'completions' is a pandas DataFrame automatically loaded from
    the input dataset. No pd.read_excel() needed.
    """
    # Build the lookup index (same logic as local script)
    person_training_dates = build_lookup_index(completions)

    # Get the ordered training list
    all_key_trainings = get_all_key_trainings()

    # Build rows — one per key role holder
    rows = []
    for first_name, last_name, role_label, role_type in KEY_ROLES:
        row = {
            "Name": f"{first_name} {last_name.upper()}",
            "Role": role_label,
            "Role Type": role_type,  # Extra column useful for filtering in Contour
        }

        reqs = {t: l for t, l in ROLE_REQUIREMENTS[role_type]}

        for tname in all_key_trainings:
            if tname not in reqs:
                # This training is not required for this role
                row[tname] = "N/A"
                # Additional column for Contour conditional formatting
                row[f"{tname} — Status"] = "N/A"
                row[f"{tname} — Priority"] = "N/A"
                continue

            level = reqs[tname]
            date = find_completion(person_training_dates, first_name, last_name, tname)

            if date:
                row[tname] = f"YES ({date})"
                row[f"{tname} — Status"] = "Completed"
                row[f"{tname} — Priority"] = level
            else:
                row[tname] = f"MISSING [{level}]"
                row[f"{tname} — Status"] = "Missing"
                row[f"{tname} — Priority"] = level

        rows.append(row)

    # FOUNDRY: Return a DataFrame. Foundry persists it as a dataset.
    return pd.DataFrame(rows)


# =============================================================================
# FOUNDRY TRANSFORM 2: Employee Training Status
# =============================================================================
# This replaces "Sheet 2: Employee Training Status" from the local script.
#
# Same pattern: @transform_df, Input, Output, return a DataFrame.
# =============================================================================

@transform_df(
    Output("/Training Compliance/Output/employee_training_status"),
    completions=Input("/Training Compliance/Data/completed_trainings_raw"),
)
def build_employee_training_status(completions):
    """
    Build the Employee Training Status table.
    One row per non-key-role employee, showing completion status for each
    Employee-level training requirement.

    FOUNDRY: 'completions' arrives as a pandas DataFrame.
    """
    # Build lookup index
    person_training_dates = build_lookup_index(completions)

    # Get unique people, excluding key role holders
    completions['_fname'] = completions['User First Name'].astype(str).str.strip().str.lower()
    completions['_lname'] = completions['User Last Name'].astype(str).str.strip().str.lower()

    people = completions.drop_duplicates(subset=['_fname', '_lname', 'Corp ID'])[
        ['Corp ID', 'User First Name', 'User Last Name', 'User Email', 'Siglum', '_fname', '_lname']
    ].copy()

    people['is_key'] = people.apply(
        lambda r: (r['_fname'], r['_lname']) in KEY_PEOPLE_SET, axis=1
    )
    employees = people[~people['is_key']].copy().reset_index(drop=True)

    # Employee training requirements
    emp_trainings = [t for t, l in ROLE_REQUIREMENTS["Employee"]]
    emp_levels = {t: l for t, l in ROLE_REQUIREMENTS["Employee"]}

    # Build rows
    rows = []
    for _, emp in employees.iterrows():
        first = emp['User First Name']
        last = emp['User Last Name']

        row = {
            "Corp ID": emp['Corp ID'],
            "First Name": first,
            "Last Name": last,
            "Email": str(emp['User Email']),
            "Siglum": str(emp['Siglum']),
        }

        done = 0
        req = len(emp_trainings)

        for tname in emp_trainings:
            level = emp_levels[tname]
            date = find_completion(person_training_dates, first, last, tname)

            if date:
                row[tname] = date
                row[f"{tname} — Status"] = "Completed"
                row[f"{tname} — Priority"] = level
                done += 1
            else:
                row[tname] = "MISSING"
                row[f"{tname} — Status"] = "Missing"
                row[f"{tname} — Priority"] = level

        row["Completed"] = done
        row["Required"] = req
        row["Compliance %"] = round(done / req * 100, 1) if req > 0 else 0.0
        row["Gaps"] = req - done

        rows.append(row)

    result = pd.DataFrame(rows)

    # Sort by most gaps first, then by last name (same as local script)
    result = result.sort_values(
        by=["Gaps", "Last Name"],
        ascending=[False, True]
    ).reset_index(drop=True)

    # FOUNDRY: Return the DataFrame. Foundry writes it as a dataset.
    return result


# =============================================================================
# FOUNDRY TRANSFORM 3: Compliance Summary
# =============================================================================
# This replaces "Sheet 3: Summary" from the local script.
#
# NOTE: This transform reads from the OTHER TWO output datasets (not the raw
# completions). Foundry handles the dependency graph automatically — it will
# build Transform 1 and Transform 2 first, then build this one.
#
# This is the Foundry equivalent of "this sheet references data from the
# other two sheets."
# =============================================================================

@transform_df(
    Output("/Training Compliance/Output/compliance_summary"),
    key_roles_df=Input("/Training Compliance/Output/key_roles_dashboard"),
    employees_df=Input("/Training Compliance/Output/employee_training_status"),
)
def build_compliance_summary(key_roles_df, employees_df):
    """
    Build the Compliance Summary.
    Aggregates statistics from the key roles and employee datasets.

    FOUNDRY: This transform depends on the outputs of the other two transforms.
    Foundry resolves this dependency automatically — no need to call the other
    functions manually.
    """
    all_key_trainings = get_all_key_trainings()
    emp_trainings = [t for t, l in ROLE_REQUIREMENTS["Employee"]]
    emp_levels = {t: l for t, l in ROLE_REQUIREMENTS["Employee"]}

    # --- Key Roles Statistics ---
    key_total = 0
    key_completed = 0
    key_m_missing = 0
    key_hr_missing = 0
    key_r_missing = 0

    for _, row in key_roles_df.iterrows():
        for tname in all_key_trainings:
            val = row.get(tname, "N/A")
            if val == "N/A":
                continue
            key_total += 1
            if val.startswith("YES"):
                key_completed += 1
            elif "MISSING [M]" in val:
                key_m_missing += 1
            elif "MISSING [HR]" in val:
                key_hr_missing += 1
            elif "MISSING [R]" in val:
                key_r_missing += 1

    key_pct = round(key_completed / key_total * 100, 1) if key_total > 0 else 0.0

    # --- Employee Statistics ---
    emp_count = len(employees_df)

    emp_hr_total = 0
    emp_hr_completed = 0
    for tname in emp_trainings:
        if emp_levels[tname] == "HR":
            emp_hr_total += emp_count
            emp_hr_completed += (employees_df[tname] != "MISSING").sum()

    emp_hr_pct = round(emp_hr_completed / emp_hr_total * 100, 1) if emp_hr_total > 0 else 0.0

    # --- Per-Training Completion Rates ---
    training_rows = []
    for tname in emp_trainings:
        done = (employees_df[tname] != "MISSING").sum()
        missing = emp_count - done
        pct = round(done / emp_count * 100, 1) if emp_count > 0 else 0.0
        training_rows.append({
            "Section": "Training Completion Rates",
            "Metric": tname,
            "Value": done,
            "Denominator": emp_count,
            "Missing": missing,
            "Percentage": pct,
        })

    # Sort by completion rate ascending (worst first)
    training_rows.sort(key=lambda x: x["Percentage"])

    # --- Build Summary Rows ---
    # In Foundry we output a flat table instead of a formatted Excel sheet.
    # Each row is a metric. This makes it easy to build KPI cards in Contour.
    total_gaps_key = key_m_missing + key_hr_missing + key_r_missing
    total_gaps_emp = int(employees_df["Gaps"].sum()) if "Gaps" in employees_df.columns else 0

    summary_rows = [
        # Key Roles section
        {"Section": "Key Roles Compliance", "Metric": "Total Key Role Holders", "Value": len(KEY_ROLES), "Denominator": None, "Missing": None, "Percentage": None},
        {"Section": "Key Roles Compliance", "Metric": "Total Training Requirements", "Value": key_total, "Denominator": None, "Missing": None, "Percentage": None},
        {"Section": "Key Roles Compliance", "Metric": "Trainings Completed", "Value": key_completed, "Denominator": key_total, "Missing": None, "Percentage": key_pct},
        {"Section": "Key Roles Compliance", "Metric": "Mandatory (M) Gaps", "Value": key_m_missing, "Denominator": None, "Missing": None, "Percentage": None},
        {"Section": "Key Roles Compliance", "Metric": "Highly Recommended (HR) Gaps", "Value": key_hr_missing, "Denominator": None, "Missing": None, "Percentage": None},
        {"Section": "Key Roles Compliance", "Metric": "Recommended (R) Gaps", "Value": key_r_missing, "Denominator": None, "Missing": None, "Percentage": None},
        # Employee section
        {"Section": "Employee Compliance", "Metric": "Total Employees", "Value": emp_count, "Denominator": None, "Missing": None, "Percentage": None},
        {"Section": "Employee Compliance", "Metric": "HR Training Requirements (total)", "Value": emp_hr_total, "Denominator": None, "Missing": None, "Percentage": None},
        {"Section": "Employee Compliance", "Metric": "HR Trainings Completed", "Value": emp_hr_completed, "Denominator": emp_hr_total, "Missing": None, "Percentage": emp_hr_pct},
        # Totals
        {"Section": "Total Gaps", "Metric": "Key Roles Gaps", "Value": total_gaps_key, "Denominator": None, "Missing": None, "Percentage": None},
        {"Section": "Total Gaps", "Metric": "Employee Gaps", "Value": total_gaps_emp, "Denominator": None, "Missing": None, "Percentage": None},
        {"Section": "Total Gaps", "Metric": "Grand Total Gaps", "Value": total_gaps_key + total_gaps_emp, "Denominator": None, "Missing": None, "Percentage": None},
    ]

    # Append per-training rows
    summary_rows.extend(training_rows)

    # FOUNDRY: Return the summary as a flat DataFrame.
    # In Contour, you can filter by "Section" to build separate KPI cards.
    return pd.DataFrame(summary_rows)
