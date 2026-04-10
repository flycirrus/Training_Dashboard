# Training Dashboard — Project Log

> Maintained by **Leo** (PMO Agent). This log is the project's institutional memory.
> At the start of every new session, Larry must read this file to understand past context.

---

## Session 1 — 2026-04-09

### Decisions Made
- Team structure established with 6 agents: Larry (Orchestrator), Sofia (HR), Max (Data Wrangler), Nina (Data Analyst), Kai (Systems Guide), Leo (PMO)
- All work is delegated by Larry — he never executes tasks directly
- All incoming files go through the "Teams inbox" folder
- All outputs must be in transfer-ready formats (CSV, Excel, PDF) for migration between local and Airbus/SkyWise environments

### Corrections & Feedback
- Renaldo requested full persona files for each agent, not just a roster listing
- Renaldo requested a PMO agent (Leo) to record all discussions, decisions, and corrections — ensuring continuity across sessions
- Two-folder workflow confirmed: **Teams inbox** = input from Renaldo to the team; **Renaldo inbox** = output from the team to Renaldo

### Key Context
- Customer: Airbus
- Systems: SkyWise, Google Workspace
- Data transfers between local computer and Airbus environment
- Goal: Build a Training Dashboard overview

### Data Analysis (Max)
- Analyzed 3 files: Training per roles Excel, Completed trainings Excel (22,089 records, 11,054 people), Chat with Natalia
- **Critical gap identified**: No employee-to-role mapping file exists. Only SMS Officers and SMS Reps are known.
- **Training name mismatch**: Names differ between requirements and completions files — a mapping table is needed
- 7 required trainings have zero completion records
- Roles from org chart (roles.png): Kevin DITTEL, Aylin ÜNLÜ, Christian TILLMANN (SMS Officers); 6 SMS Representatives; Andre WALTER (Manager)

### Deliverables Produced (Nina)
- **Method - Training Dashboard Overview.md** → Renaldo inbox
  - 5-step methodology: Role Assignment → Training Name Mapping → Cross-Reference → Dashboard → Transfer
- **Training Dashboard Template.xlsx** → Renaldo inbox
  - 5 sheets: Role Assignment (pre-filled), Training Name Mapping, Requirements Matrix (color-coded), Dashboard template, Instructions

### Training Compliance Dashboard (Max + Nina)
Renaldo requested a live dashboard, not just a template. Two views:
1. **Key Roles Dashboard** — 10 people (3 SMS Officers, 6 Safety Reps, 1 Manager) with each required training checked against actual completions. Color-coded: green=done, red=mandatory gap, orange=HR gap, yellow=R gap.
2. **Employee Training Status** — 11,045 employees checked against 8 required trainings. Sorted by most gaps first.
3. **Summary** — Overall compliance: ~12% for key roles, ~13% for employees. 78,615 total gaps.

Key findings:
- Several trainings have ZERO completions (SPC visit, Product liability, BMS:POM, Influence without Authority, AW SARI)
- Most employees only completed 1-2 of 8 required trainings
- Bulk completions are Onboarding, PPS p1, PPS p2

Deliverable: **Training Compliance Dashboard.xlsx** → Renaldo inbox (953 KB)

### QA Review (Ravi — hired 2026-04-09)
Sofia hired **Ravi** as QA & Code Review Specialist. He performed a full independent review:

**Discrepancies found vs v1:**
1. Column ordering was wrong — Part 1/Part 2 were out of sequence → FIXED in v2
2. v1 was missing 3 trainings (PPS p1, PPS p2, Introduction to Airbus SMS) from Key Roles sheet → FIXED in v2
3. Andre WALTER has zero records in the LMS data — may have different spelling or no completions
4. Two LMS trainings ("SMS for Laboratory Tests Activity", "CASID initiative") exist in completions but aren't in the requirements matrix
5. 21 "Exempt" records filtered out (were included in v1)

**Deliverables produced:**
- **build_dashboard.py** → Renaldo inbox — clean, modular, well-commented script with constants at top for easy modification
- **Training Compliance Dashboard v2.xlsx** → Renaldo inbox — verified, corrected dashboard with proper column ordering
- **QA Report.md** → Renaldo inbox — full verification report

**Verified numbers:** Key roles 12.9% compliance, Employees 11.1% compliance. Low rates largely driven by 7 trainings with zero LMS completions.

### SkyWise / Foundry Adaptation (Kai)
Renaldo requested to use the Python script in SkyWise. Key finding: **SkyWise runs on Palantir Foundry**.

**Deliverables produced:**
- **SkyWise Transfer Guide.md** → Renaldo inbox — comprehensive guide covering:
  - Part A: How to upload data to Foundry (manual + Data Connection)
  - Part B: Adapting the Python script (local pandas → Foundry @transform_df decorators)
  - Part C: Dashboard options in SkyWise (Contour recommended for quick start, Workshop for interactive app)
  - Part D: Google Workspace alternative
  - Part E: Keeping data in sync across environments
- **build_dashboard_foundry.py** → Renaldo inbox — Foundry-compatible version of the script
  - Uses @transform_df decorators with Input/Output
  - Three transforms: key_roles, employee_status, summary
  - Same core logic, adapted I/O layer
  - Heavily commented for Foundry onboarding

### Action Items
- [x] ~~Awaiting first data/files in the Teams inbox~~ — Received and analyzed
- [x] ~~Build live compliance dashboard~~ — Delivered (v1)
- [x] ~~QA review and rebuild~~ — Delivered (v2) with fixes
- [x] ~~SkyWise transfer guide~~ — Delivered with Foundry-adapted script
- [ ] **Gap to resolve**: Get role assignments for SMS Case Collector, Assessor, Leader, and Manager roles
- [ ] Investigate Andre WALTER — may have different name spelling in LMS
- [ ] Renaldo to test Foundry script in actual SkyWise environment

---
