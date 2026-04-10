import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from collections import defaultdict

print("Reading data...")
completed = pd.read_excel('Teams inbox/Completed trainings.xlsx')
completed['User Last Name'] = completed['User Last Name'].astype(str).str.strip()
completed['User First Name'] = completed['User First Name'].astype(str).str.strip()
completed['_lname'] = completed['User Last Name'].str.lower()
completed['_fname'] = completed['User First Name'].str.lower()
completed['_title'] = completed['Training Title'].str.lower()

# ── Key role holders ──
key_roles = [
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
key_people_set = set((fn.lower(), ln.lower()) for fn, ln, _, _ in key_roles)

# ── Training classification: assign a canonical training key to each row ──
def classify_training(title_lower):
    """Map a training title to canonical key(s)."""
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

# Build lookup: (fname_lower, lname_lower, training_key) -> latest_date
print("Building lookup index...")
person_training_dates = {}
for _, row in completed.iterrows():
    fname = row['_fname']
    lname = row['_lname']
    title = row['_title']
    date = row['Training Record Completion Date']

    keys = classify_training(title)
    for k in keys:
        pk = (fname, lname, k)
        if pk not in person_training_dates or (pd.notna(date) and (pd.isna(person_training_dates[pk]) or date > person_training_dates[pk])):
            person_training_dates[pk] = date

def find_completion(first_name, last_name, training_name):
    pk = (first_name.lower(), last_name.lower(), training_name)
    d = person_training_dates.get(pk)
    if d is None or pd.isna(d):
        return None
    if isinstance(d, pd.Timestamp):
        return d.strftime('%Y-%m-%d')
    return str(d)[:10]

print(f"Lookup index built: {len(person_training_dates)} entries")

# ── Role-training requirements ──
role_requirements = {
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

# ── Styles ──
header_font = Font(bold=True, size=11, color="FFFFFF")
header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
green_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
red_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
orange_fill = PatternFill(start_color="FFD966", end_color="FFD966", fill_type="solid")
yellow_fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
thin_border = Border(
    left=Side(style='thin'), right=Side(style='thin'),
    top=Side(style='thin'), bottom=Side(style='thin')
)
center_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
left_align = Alignment(horizontal='left', vertical='center', wrap_text=True)

def style_header(ws, row, max_col):
    for col in range(1, max_col + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        cell.border = thin_border

def style_cell(ws, row, col, fill=None):
    cell = ws.cell(row=row, column=col)
    cell.border = thin_border
    cell.alignment = center_align if col > 2 else left_align
    if fill:
        cell.fill = fill

# ══════════════════════════════════════════════════
# CREATE WORKBOOK
# ══════════════════════════════════════════════════
wb = openpyxl.Workbook()

# ════════════ SHEET 1: Key Roles Dashboard ════════════
print("Building Sheet 1: Key Roles Dashboard...")
ws1 = wb.active
ws1.title = "Key Roles Dashboard"

all_key_trainings = []
seen = set()
for role_type in ["SMS Officer", "Safety Rep", "Manager"]:
    for tname, level in role_requirements[role_type]:
        if tname not in seen:
            all_key_trainings.append(tname)
            seen.add(tname)

ws1.cell(row=1, column=1, value="Name")
ws1.cell(row=1, column=2, value="Role")
for i, tname in enumerate(all_key_trainings):
    ws1.cell(row=1, column=3 + i, value=tname)
max_col1 = 2 + len(all_key_trainings)
style_header(ws1, 1, max_col1)

row_idx = 2
key_total = 0
key_completed_count = 0
key_m_missing = 0
key_hr_missing = 0
key_r_missing = 0

for first_name, last_name, role_label, role_type in key_roles:
    ws1.cell(row=row_idx, column=1, value=f"{first_name} {last_name.upper()}")
    ws1.cell(row=row_idx, column=2, value=role_label)
    style_cell(ws1, row_idx, 1)
    style_cell(ws1, row_idx, 2)

    reqs = {t: l for t, l in role_requirements[role_type]}

    for i, tname in enumerate(all_key_trainings):
        col = 3 + i
        if tname not in reqs:
            ws1.cell(row=row_idx, column=col, value="—")
            style_cell(ws1, row_idx, col)
            continue

        level = reqs[tname]
        key_total += 1
        date = find_completion(first_name, last_name, tname)

        if date:
            key_completed_count += 1
            ws1.cell(row=row_idx, column=col, value=f"YES ({date})")
            style_cell(ws1, row_idx, col, fill=green_fill)
        else:
            ws1.cell(row=row_idx, column=col, value=f"MISSING [{level}]")
            if level == "M":
                key_m_missing += 1
                style_cell(ws1, row_idx, col, fill=red_fill)
            elif level == "HR":
                key_hr_missing += 1
                style_cell(ws1, row_idx, col, fill=orange_fill)
            else:
                key_r_missing += 1
                style_cell(ws1, row_idx, col, fill=yellow_fill)

    row_idx += 1

ws1.column_dimensions['A'].width = 25
ws1.column_dimensions['B'].width = 32
for i in range(len(all_key_trainings)):
    ws1.column_dimensions[get_column_letter(3 + i)].width = 22
ws1.freeze_panes = 'C2'

key_pct = round(key_completed_count / key_total * 100, 1) if key_total > 0 else 0
print(f"  Key roles: {len(key_roles)} people, {key_completed_count}/{key_total} completed ({key_pct}%)")

# ════════════ SHEET 2: Employee Training Status ════════════
print("Building Sheet 2: Employee Training Status...")
ws2 = wb.create_sheet("Employee Training Status")

# Get unique people, excluding key role holders
people = completed.drop_duplicates(subset=['_fname', '_lname', 'Corp ID'])[
    ['Corp ID', 'User First Name', 'User Last Name', 'User Email', 'Siglum', '_fname', '_lname']
].copy()
people['is_key'] = people.apply(
    lambda r: (r['_fname'], r['_lname']) in key_people_set, axis=1
)
employees = people[~people['is_key']].copy().reset_index(drop=True)

emp_trainings = [t for t, l in role_requirements["Employee"]]
emp_levels = {t: l for t, l in role_requirements["Employee"]}

emp_headers = ["Corp ID", "First Name", "Last Name", "Email", "Siglum"] + emp_trainings + ["Completed", "Required", "Compliance %"]
for i, h in enumerate(emp_headers):
    ws2.cell(row=1, column=i+1, value=h)
max_col2 = len(emp_headers)
style_header(ws2, 1, max_col2)

# Build all employee data first
print(f"  Processing {len(employees)} employees...")
emp_rows = []
for idx, emp in employees.iterrows():
    first = emp['User First Name']
    last = emp['User Last Name']
    corp_id = emp['Corp ID']
    email = str(emp['User Email'])
    siglum = str(emp['Siglum'])

    done = 0
    req = len(emp_trainings)
    row_data = [corp_id, first, last, email, siglum]

    for tname in emp_trainings:
        date = find_completion(first, last, tname)
        if date:
            row_data.append(date)
            done += 1
        else:
            row_data.append("MISSING")

    row_data.extend([done, req, round(done / req * 100, 1)])
    gaps = req - done
    emp_rows.append((gaps, row_data))

emp_rows.sort(key=lambda x: (-x[0], x[1][2]))

print(f"  Writing {len(emp_rows)} rows to sheet...")
row_idx = 2
for gaps, row_data in emp_rows:
    for col_idx, val in enumerate(row_data):
        ws2.cell(row=row_idx, column=col_idx + 1, value=val)

        if 5 <= col_idx < 5 + len(emp_trainings):
            tname = emp_trainings[col_idx - 5]
            level = emp_levels[tname]
            if val == "MISSING":
                fill = orange_fill if level == "HR" else yellow_fill
            else:
                fill = green_fill
            style_cell(ws2, row_idx, col_idx + 1, fill=fill)
        else:
            style_cell(ws2, row_idx, col_idx + 1)

    row_idx += 1

ws2.column_dimensions['A'].width = 12
ws2.column_dimensions['B'].width = 18
ws2.column_dimensions['C'].width = 18
ws2.column_dimensions['D'].width = 35
ws2.column_dimensions['E'].width = 12
for i in range(len(emp_trainings)):
    ws2.column_dimensions[get_column_letter(6 + i)].width = 20
for i in range(3):
    ws2.column_dimensions[get_column_letter(6 + len(emp_trainings) + i)].width = 14
ws2.freeze_panes = 'F2'

print(f"  Employee rows written: {len(emp_rows)}")

# ════════════ SHEET 3: Summary ════════════
print("Building Sheet 3: Summary...")
ws3 = wb.create_sheet("Summary")

title_font = Font(bold=True, size=14, color="1F4E79")
section_font = Font(bold=True, size=12, color="1F4E79")
bold_font = Font(bold=True, size=11)
normal_font = Font(size=11)

ws3.cell(row=1, column=1, value="Training Compliance Dashboard - Summary")
ws3.cell(row=1, column=1).font = title_font
ws3.merge_cells('A1:E1')

ws3.cell(row=3, column=1, value="KEY ROLES COMPLIANCE").font = section_font
ws3.cell(row=4, column=1, value="Total Key Role Holders:").font = bold_font
ws3.cell(row=4, column=2, value=len(key_roles)).font = normal_font
ws3.cell(row=5, column=1, value="Total Training Requirements:").font = bold_font
ws3.cell(row=5, column=2, value=key_total).font = normal_font
ws3.cell(row=6, column=1, value="Completed:").font = bold_font
ws3.cell(row=6, column=2, value=key_completed_count).font = normal_font
ws3.cell(row=7, column=1, value="Overall Compliance:").font = bold_font
ws3.cell(row=7, column=2, value=f"{key_pct}%").font = normal_font
ws3.cell(row=7, column=2).fill = green_fill if key_pct >= 80 else (orange_fill if key_pct >= 50 else red_fill)
ws3.cell(row=8, column=1, value="Mandatory (M) Gaps:").font = bold_font
ws3.cell(row=8, column=2, value=key_m_missing).font = normal_font
ws3.cell(row=8, column=2).fill = red_fill if key_m_missing > 0 else green_fill
ws3.cell(row=9, column=1, value="Highly Recommended (HR) Gaps:").font = bold_font
ws3.cell(row=9, column=2, value=key_hr_missing).font = normal_font
ws3.cell(row=10, column=1, value="Recommended (R) Gaps:").font = bold_font
ws3.cell(row=10, column=2, value=key_r_missing).font = normal_font

ws3.cell(row=12, column=1, value="EMPLOYEE COMPLIANCE (HR-level trainings)").font = section_font

emp_count = len(emp_rows)
emp_hr_total = 0
emp_hr_completed = 0
for _, row_data in emp_rows:
    for i, tname in enumerate(emp_trainings):
        if emp_levels[tname] == "HR":
            emp_hr_total += 1
            if row_data[5 + i] != "MISSING":
                emp_hr_completed += 1

emp_hr_pct = round(emp_hr_completed / emp_hr_total * 100, 1) if emp_hr_total > 0 else 0

ws3.cell(row=13, column=1, value="Total Employees:").font = bold_font
ws3.cell(row=13, column=2, value=emp_count).font = normal_font
ws3.cell(row=14, column=1, value="HR Training Requirements (total):").font = bold_font
ws3.cell(row=14, column=2, value=emp_hr_total).font = normal_font
ws3.cell(row=15, column=1, value="HR Trainings Completed:").font = bold_font
ws3.cell(row=15, column=2, value=emp_hr_completed).font = normal_font
ws3.cell(row=16, column=1, value="HR Compliance Rate:").font = bold_font
ws3.cell(row=16, column=2, value=f"{emp_hr_pct}%").font = normal_font
ws3.cell(row=16, column=2).fill = green_fill if emp_hr_pct >= 80 else (orange_fill if emp_hr_pct >= 50 else red_fill)

ws3.cell(row=18, column=1, value="TRAINING COMPLETION RATES (ALL EMPLOYEES)").font = section_font
ws3.cell(row=19, column=1, value="Training").font = bold_font
ws3.cell(row=19, column=2, value="Completed").font = bold_font
ws3.cell(row=19, column=3, value="Missing").font = bold_font
ws3.cell(row=19, column=4, value="Completion %").font = bold_font
style_header(ws3, 19, 4)

training_stats = []
for i, tname in enumerate(emp_trainings):
    done = sum(1 for _, rd in emp_rows if rd[5 + i] != "MISSING")
    pct = round(done / emp_count * 100, 1) if emp_count > 0 else 0
    training_stats.append((tname, done, emp_count - done, pct))

training_stats.sort(key=lambda x: x[3])

for j, (tname, done, missing, pct) in enumerate(training_stats):
    r = 20 + j
    ws3.cell(row=r, column=1, value=tname).font = normal_font
    ws3.cell(row=r, column=2, value=done).font = normal_font
    ws3.cell(row=r, column=3, value=missing).font = normal_font
    ws3.cell(row=r, column=4, value=f"{pct}%").font = normal_font
    ws3.cell(row=r, column=4).fill = green_fill if pct >= 80 else (orange_fill if pct >= 50 else red_fill)
    for c in range(1, 5):
        ws3.cell(row=r, column=c).border = thin_border

total_gaps_key = key_m_missing + key_hr_missing + key_r_missing
total_gaps_emp = sum(g for g, _ in emp_rows)
r_final = 20 + len(training_stats) + 1
ws3.cell(row=r_final, column=1, value="TOTAL GAPS TO CLOSE").font = section_font
ws3.cell(row=r_final + 1, column=1, value="Key Roles:").font = bold_font
ws3.cell(row=r_final + 1, column=2, value=total_gaps_key).font = normal_font
ws3.cell(row=r_final + 2, column=1, value="Employees:").font = bold_font
ws3.cell(row=r_final + 2, column=2, value=total_gaps_emp).font = normal_font
ws3.cell(row=r_final + 3, column=1, value="Grand Total:").font = bold_font
ws3.cell(row=r_final + 3, column=2, value=total_gaps_key + total_gaps_emp)
ws3.cell(row=r_final + 3, column=2).font = Font(bold=True, size=12, color="CC0000")

ws3.column_dimensions['A'].width = 42
ws3.column_dimensions['B'].width = 14
ws3.column_dimensions['C'].width = 14
ws3.column_dimensions['D'].width = 16

# ── Save ──
output_path = "/Users/renaldo/Desktop/Github YT/Training Dashboard/Renaldo inbox/Training Compliance Dashboard.xlsx"
wb.save(output_path)
print(f"\nDashboard saved to: {output_path}")
print(f"Key roles: {len(key_roles)} people, {key_completed_count}/{key_total} completed ({key_pct}%)")
print(f"Employees: {emp_count} people, HR compliance: {emp_hr_pct}%")
print(f"Total gaps to close: {total_gaps_key + total_gaps_emp} (Key: {total_gaps_key}, Employees: {total_gaps_emp})")
