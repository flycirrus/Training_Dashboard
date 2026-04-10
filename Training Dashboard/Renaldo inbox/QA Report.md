# QA Report: Training Compliance Dashboard v2

**Reviewer:** Ravi (QA & Code Review Specialist)
**Date:** 2026-04-09
**Scope:** Verification of source data, dashboard logic, column ordering, and output correctness

---

## 1. Source Data Verification

### Completed Trainings File
- **Records:** 22,089 total rows; 22,068 after filtering to Completed/Completed (Equivalent) status
- **Excluded:** 21 records with "Exempt" status
- **Columns:** Training Object ID, Training Title, Siglum, Corp ID, User First Name, User Last Name, User Email, Training Record Status, Training Record Completion Date
- **Unique training titles in LMS:** 14

### Training Titles Found in LMS (with record counts)
| LMS Title | Records |
|-----------|---------|
| AW_BASIC AW Continued Airworthiness | 160 |
| How to Identify and Issue Safety Related Events | 787 |
| Just & Fair Basics for Safety Reporting Principles - English version | 887 |
| OUR VISION for Aviation Safety - English version | 530 |
| Onboarding Aviation Safety (English version) | 6,897 |
| Part 1 of 2 : PPS Overview and Governance | 6,119 |
| Part 2 of 2: PPS Structure and Tools | 5,914 |
| SMS for SMS Officers - refresher training | 14 |
| SMS&Me Team Talk - part I/II (update 2021) | 413 |
| SMS&Me Team Talk - part II/II (update 2021) | 304 |
| Safety Management System (SMS) for Laboratory Tests Activity | 10 |
| Safety Management System with Airbus Commercial Suppliers: CASID initiative | 34 |
| VIRTUAL CLASS SMS for SMS network (DOA & Engineering) - Part 1 | 13 |
| VIRTUAL CLASS SMS for SMS network (DOA & Engineering) - Part 2 | 7 |

### Trainings with NO LMS Completions (confirmed absent)
- SMS for SMS Officer (non-refresher variant) -- **NOT in LMS data at all**
- SPC (visit) -- no records
- Introduction to Airbus SMS -- no records
- AW_Occurrences and SARI writing -- no records
- Product liability awareness -- no records
- BMS:POM Representatives -- no records
- Influence without Authority -- no records

---

## 2. Key Role Holders Verification

### People found in completions data (matched by exact first + last name)

| Person | Role | Records Found | Trainings Completed (role-specific) |
|--------|------|---------------|-------------------------------------|
| Kevin Dittel | SMS Officer | 2 | 0/11 (0%) |
| Aylin Ünlü | SMS Officer | 5 (excl. Helena Weigel-Akgünlü) | 2/11 (18.2%) |
| Christian Tillmann | SMS Officer | 1 | 0/11 (0%) |
| Cristina Irimie | Safety Rep | 4 | 3/9 (33.3%) |
| Knut Denkler | Safety Rep | 4 | 3/9 (33.3%) |
| Peter Seitz | Safety Rep | 3 | 2/9 (22.2%) |
| Markus Klug | Safety Rep | 2 | 0/9 (0%) |
| Claus Schneider | Safety Rep | 2 | 1/9 (11.1%) |
| Markus Andres | Safety Rep | 2 | 1/9 (11.1%) |
| Andre Walter | Manager | 0 | 0/10 (0%) |

### Notable findings per person

- **Kevin DITTEL:** Has Onboarding and SMS network Part 1 -- but SMS Officers don't require Part 1 or Onboarding per the requirements matrix, so these don't count toward his SMS Officer compliance.
- **Aylin ÜNLÜ:** Completed How to Identify Safety Events, Just & Fair, Onboarding, SMS&Me Talk I and II. Only How to Identify and Just & Fair count for SMS Officer role.
- **Christian TILLMANN:** Only has Onboarding, which is not required for SMS Officers.
- **Markus KLUG:** Has Onboarding and "SMS for Laboratory Tests Activity" -- neither counts for Safety Rep requirements.
- **Andre WALTER:** No records found matching first name "Andre" and last name "Walter" exactly. There are many Walters in the data (Michael, Jörg, Stefan, etc.) but none with first name "Andre". This person has zero completions in the LMS export.

---

## 3. Column Ordering Fix (v1 vs v2)

### v1 Column Order (INCORRECT)
In the v1 dashboard, trainings appeared in this order:
1. SMS for SMS network part 2
2. SMS for SMS Officer
3. BMS:POM Representatives
4. SMS for SMS Officer Refresher
5. SPC (visit)
6. How to Identify Safety Events
7. Just & Fair basics
8. AW_Basic Continued Airworthiness
9. AW_Occurrences and SARI writing
10. Product liability awareness
11. Influence without Authority
12. SMS for SMS network part 1 (**Part 1 appeared AFTER Part 2!**)
13. Onboarding - Aviation Safety
14. SMS & me team talk (part I)
15. SMS & me team talk (Part II)
16. OUR VISION for Aviation Safety

**Problem:** Part 1 was placed at position 12 while Part 2 was at position 1. Also, trainings were grouped by role rather than in logical sequence.

### v2 Column Order (FIXED)
All 19 trainings now appear in logical order:
1. SMS for SMS network part 1
2. SMS for SMS network part 2
3. SMS for SMS Officer
4. SMS for SMS Officer Refresher
5. SPC (visit)
6. Onboarding - Aviation Safety
7. Introduction to Airbus SMS
8. SMS & me team talk (part I)
9. SMS & me team talk (Part II)
10. How to Identify Safety Events
11. Just & Fair basics
12. PPS part 1
13. PPS part 2
14. AW_Basic Continued Airworthiness
15. AW_Occurrences and SARI writing
16. Product liability awareness
17. BMS:POM Representatives
18. Influence without Authority
19. OUR VISION for Aviation Safety

---

## 4. Discrepancies Between v1 Assumptions and Actual Data

| Issue | Detail |
|-------|--------|
| Training name variations | LMS titles contain extra suffixes like "(English version)", "(update 2021)", "- Getting to Grips". The matching logic uses substring matching to handle this correctly. |
| "SMS for SMS Officer" (non-refresher) | v1 marked this as MISSING for all SMS Officers. Confirmed: this training genuinely does not appear in the LMS data. Only the refresher variant exists. |
| Andre WALTER | Not found in completions data at all. His first name may be spelled differently in the LMS (e.g., "André") or he may not have any completions. |
| v1 missing PPS and Introduction to Airbus SMS columns | v1 did not include PPS part 1, PPS part 2, or Introduction to Airbus SMS in the Key Roles dashboard. v2 includes all 19 trainings (those not required for a role show as em-dash). |
| Markus KLUG false match risk | There are other people named "Klug" (Marcel Klug, Roland Klug) in the data. The script matches on exact first name + last name to avoid false positives. |
| Claus SCHNEIDER false match risk | 59 records contain "Schneider" but only 2 belong to Claus Schneider specifically. Exact matching handles this correctly. |

---

## 5. Compliance Summary

### Key Roles (10 people)
- **Average compliance:** 12.9%
- **Fully compliant:** 0 out of 10
- **Highest:** Cristina IRIMIE and Knut DENKLER at 33.3% (3/9 each)
- **Lowest:** Kevin DITTEL, Christian TILLMANN, Markus KLUG, Andre WALTER at 0%

### Employees (11,052 people)
- **Average compliance:** 11.1%
- **Fully compliant:** 0 out of 11,052
- **Note:** SPC (visit) and Product liability awareness have zero completions for anyone, making 100% compliance impossible with current LMS data.

### Per-Training Completion (Employee level)
| Training | Completed | Rate |
|----------|-----------|------|
| SPC (visit) | 0 | 0% |
| Onboarding - Aviation Safety | 6,897 | 62.4% |
| SMS & me team talk (part I) | 413 | 3.7% |
| SMS & me team talk (Part II) | 304 | 2.8% |
| How to Identify Safety Events | 787 | 7.1% |
| Just & Fair basics | 887 | 8.0% |
| OUR VISION for Aviation Safety | 530 | 4.8% |
| Product liability awareness | 0 | 0% |

---

## 6. Data Quality Issues

1. **7 of 19 canonical trainings have zero completions** -- these trainings may be tracked in a different system, delivered in-person without LMS recording, or not yet offered.
2. **"Exempt" status records (21)** were excluded -- these may warrant review to understand why certain people are exempt.
3. **Two additional LMS trainings not in requirements matrix:** "Safety Management System (SMS) for Laboratory Tests Activity" (10 records) and "Safety Management System with Airbus Commercial Suppliers: CASID initiative" (34 records). These are not mapped to any canonical training.
4. **Andre WALTER has no LMS records** -- may need manual verification or alternate name spelling.
5. **Completion dates span 2018-2026** -- no expiry logic has been applied. If trainings expire after a certain period, additional filtering may be needed.

---

## 7. Files Produced

| File | Description |
|------|-------------|
| `Renaldo inbox/build_dashboard.py` | Clean, commented Python script |
| `Renaldo inbox/Training Compliance Dashboard v2.xlsx` | Dashboard with 3 sheets |
| `Renaldo inbox/QA Report.md` | This report |
