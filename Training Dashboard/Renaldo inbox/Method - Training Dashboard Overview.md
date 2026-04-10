# Method - Training Dashboard Overview

## Overview

Building a Training Dashboard to track SMS training compliance across Airbus Engineering (KI). The challenge: we have required trainings per role, and completion records, but no clean link between them. This document outlines the step-by-step methodology to bridge that gap and produce a usable compliance dashboard.

---

## Step 1: Build the Role Assignment Table

Start with the known role holders from the org chart:

- **SMS Officers:** Kevin DITTEL (Affiliate), Aylin UNLU (Central DOA/POA), Christian TILLMANN (Functional)
- **SMS Representatives:** Cristina IRIMIE, Knut DENKLER, Peter SEITZ, Markus KLUG, Claus SCHNEIDER, Markus ANDRES
- **Head of Engineering:** Christian TILLMANN
- **POA Responsible Manager:** Andre WALTER

**Gap:** No file maps employees to SMS Case Collector, SMS Case Assessor, SMS Case Leader, or Manager roles. Ask Natalia or line managers for this.

Everyone not assigned a specific role defaults to **"Employee"**.

---

## Step 2: Build the Training Name Mapping

The training names DON'T match between the requirements file and the completions file. A lookup/mapping table is needed:

| Required Training Name | Completed Training Name |
|---|---|
| SMS for SMS network part 1 | VIRTUAL CLASS SMS for SMS network (DOA & Engineering) - Part 1 |
| SMS for SMS network part 2 | VIRTUAL CLASS SMS for SMS network Part 2 |
| SMS for SMS Officer Refresher | SMS for SMS Officers - refresher training |
| Onboarding - Aviation Safety | Onboarding Aviation Safety (English version) |
| How to Identify Safety Events | How to Identify and Issue Safety Related Events |
| Just & Fair basics | Just & Fair Basics for Safety Reporting |
| PPS part 1 | Part 1 of 2: PPS Overview and Governance |
| PPS part 2 | Part 2 of 2: PPS Structure and Tools |
| SMS & me team talk (part I) | SMS&Me Team Talk - part I/II |
| SMS & me team talk (Part II) | SMS&Me Team Talk - part II/II |
| AW_Basic Continued Airworthiness | AW_BASIC AW Continued Airworthiness |

**Trainings with NO completions found:**

- SMS for SMS Officer (full course)
- SPC (visit)
- Introduction to Airbus SMS
- Influence without Authority
- Product liability awareness
- AW_Occurrences and SARI writing
- BMS:POM Representatives

---

## Step 3: Cross-Reference (The Core Logic)

For each employee:

1. **Look up their role** in the Role Assignment table
2. **Find which trainings are required** for that role (M = Mandatory, HR = Highly Recommended, R = Recommended)
3. **Check the Completed Trainings list** (using the mapped name) for that person's Corp ID
4. **Mark as:** Completed (with date), or Gap

This is the heart of the dashboard. Every cell in the final output is the result of this cross-reference.

---

## Step 4: Build the Dashboard

- **Overview per person:** Name, role, each required training status
- **Overview per role:** % compliance for each training
- **KPIs:**
  - % Mandatory (M) completed
  - % Highly Recommended (HR) completed
  - Overall gaps count
- **Color coding:**
  - Green = Completed
  - Red = Mandatory gap
  - Orange = Highly Recommended gap
  - Yellow = Recommended gap

---

## Step 5: Transfer to SkyWise / Google Workspace

### Option A: Google Sheets
- Upload the Excel to Google Drive, use Google Sheets for live collaboration
- Use VLOOKUP/INDEX-MATCH for cross-referencing
- Conditional formatting for the dashboard view

### Option B: SkyWise
- If SkyWise supports data import, export as CSV and import
- Check if SkyWise has built-in dashboard tools

### Option C: Local Excel
- Keep working in Excel with pivot tables and conditional formatting
- Good for prototyping, less ideal for collaboration

**Recommendation:** Start in Excel/Google Sheets to prototype, then migrate to SkyWise if required.

---

## Tips for Speed

- Handle the **"Employee" role first** -- it is the majority and has the fewest requirements
- Use **VLOOKUP or INDEX-MATCH** in Excel to automate the cross-check
- **Pivot tables** for quick compliance summaries
- **Filter by Siglum** to break down by department
