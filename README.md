# Remote Work Trends, Employee Experience and Productivity Analysis

**AnalystLab Africa | Experience Lab Internship Programme | Week 7 | Track A: Data Analytics**
**Author:** Stephanie Georgewill Alaye

## Project overview

This project analyses two remote-working surveys, 2020 (1,507 respondents) and 2021 (1,512 respondents), for a simulated human resources and workplace-strategy consulting client. The data is prepared and cleaned in Python, modelled in Power BI, and presented in a five-page interactive dashboard:

1. Remote Work Overview
2. Remote Work Preferences
3. Productivity and Employee Experience
4. Remote Work Barriers
5. Employer Policies and Hybrid Work

## Deliverables

| # | Required deliverable | File |
|---|---|---|
| 1 | Power BI .pbix file | `Remote Work Trends, Employee Experience and Productivity Dashboard.pbix` |
| 2 | Python data preparation scripts | `Remote_Work_Data_Preparation.py` and `Remote Work Trends, Employee Experience and Productivity Analysis.ipynb` |
| 3 | Data-quality assessment | `Data_Quality_Assessment.pdf` |
| 4 | KPI definition sheet | `KPI_Definition_Sheet.pdf` |
| 5 | Interactive dashboard screenshots | `screenshots/` (one image per page) |
| 6 | Validation evidence | `Validation_Evidence.pdf` and `python_validation_kpis.csv` |
| 7 | Executive summary of findings and recommendations | `Executive_Summary.pdf` |
| 8 | README documentation | `README.md` |

## Folder structure

```
01_data_raw/          2020_rws.csv, 2021_rws.csv (supplied, unchanged)
02_scripts/           Remote_Work_Data_Preparation.py
                      Remote Work Trends, Employee Experience and Productivity Analysis.ipynb
03_data_clean/        rws_2020_renamed.csv, rws_2021_renamed.csv
                      clean_2020.csv, clean_2021.csv, clean_combined_common.csv
                      barriers_2020_*, aspects_2020_*, colleague_barriers_2021_*,
                      barrier_change_2021_long.csv
04_documentation/     data_dictionary.csv, cleaning_log.csv, category_profile.csv,
                      numeric_summary.csv
                      Data_Quality_Assessment.pdf, KPI_Definition_Sheet.pdf,
                      Validation_Evidence.pdf, Executive_Summary.pdf, README.md
05_dashboard/         Remote Work Trends, Employee Experience and Productivity Dashboard.pbix
                      screenshots/
06_validation/        python_validation_kpis.csv, validation screenshots
```

## How to reproduce

1. Put `2020_rws.csv` and `2021_rws.csv` in the same folder as the script or notebook.
2. Run `Remote_Work_Data_Preparation.py` (or the notebook cells in order). The five steps run in sequence, and each reads the files written by the previous one:
   - **Step 1, inspect:** shape, duplicates, Response ID, missing values and column lists.
   - **Step 2, rename:** short column names, `survey_year`, the data dictionary, the answer-category profile and the numeric summary.
   - **Step 3, clean and standardise:** aligned labels, numeric scores, impossible values blanked, skip-logic checks, barrier tables and the cleaning log.
   - **Step 4, occupation:** `occupation_major` and `occupation_sub` aligned across the two years.
   - **Step 5, dashboard tables:** same-period reported and preferred remote time, barrier exposure tables and `python_validation_kpis.csv`.
3. In Power BI Desktop:
   - Import the clean files and rename the tables (`Combined`, `Survey2020`, `Survey2021` and the barrier tables).
   - Create the `Dim_Year` table.
   - Relate tables on `respondent_key`, never on `Response ID`.
   - Add the DAX measures listed in the KPI definition sheet.
   - Build the five pages and compare the cards with `python_validation_kpis.csv`.

## Business problem

**The problem.** Organisations need to understand how remote working shapes employee experience, preferences, self-reported productivity and organisational support, and what stops people from working remotely well.

**Why it matters.** Remote and hybrid policies affect where people work, how teams collaborate, how much time goes on commuting and caring, and how attractive an employer is. Policy set without evidence risks forcing arrangements that employees do not want or that make collaboration harder.

**Intended user.** HR leaders and workplace-strategy consultants, and the executives they advise.

**Decisions the findings can support**
- How much remote and hybrid working to allow, and whether to require workplace attendance.
- Where to invest to remove barriers such as collaboration, isolation, tasks that are hard to do remotely, and caring responsibilities.
- How to prepare and support managers who manage remote staff.
- Which survey measures to track next, and where objective productivity data is needed.

**Limits of the evidence**
- All productivity results are **self-reported** perceptions. The data has no measured output or company performance.
- The 2020 and 2021 files are **separate samples**. Response ID is not a shared person ID, so nothing here says the same people changed their minds.
- The surveys differ in structure (73 vs 109 columns), wording and reference periods, so only comparable questions are compared.
- Results show association, not cause. Representativeness is unknown, so Metro/Regional results are not treated as national.
- Many questions were asked only of some respondents (skip logic). Percentages use the people who were asked as the base.
- The 2020 barrier results are indicative because three question blocks have answers that do not match their column headers (see `Data_Quality_Assessment.pdf`).

## Success criteria

| # | Criterion | How it is measured | Result |
|---|---|---|---|
| 1 | Dashboard calculations reconcile with independent checks | 12 headline KPIs for each survey year (24 values) recalculated in Python and compared with the Power BI cards | Met. All 24 values match to one decimal place (`Validation_Evidence.pdf`) |
| 2 | Percentages use the correct denominator and missing answers are not counted as negatives | Every blank checked against the survey's skip logic; base set to the people who were asked | Met. 7 of 7 skip-logic checks matched exactly (`Validation_Evidence.pdf`) |
| 3 | Year-to-year comparisons use only comparable questions | Question-by-question comparability table covering 17 topics; wording and reference-period differences recorded | Met. Documented in `Data_Quality_Assessment.pdf` |
| 4 | Dashboard offers year and respondent-category filters | Slicers for year, Metro/Regional, industry, occupation, organisation size and age group | See the dashboard screenshots |
| 5 | All cleaning and transformation decisions are documented | Cleaning log entries and a data dictionary covering every column | Met. 28 log entries and a data dictionary of 182 columns (73 + 109) |

## Key assumptions and decisions

- The 2020 and 2021 files are separate samples: no respondent matching and no claims that individuals changed.
- Only comparable questions are compared across years, and reference periods are stated.
- Blank answers are treated as "not asked" after checking against the survey's skip logic.
- Remote-time bands are converted to a numeric midpoint estimate (Rarely or never = 0, Less than 10% = 5, otherwise the stated %), so averages are approximate.
- Productivity is described as self-reported or perceived.
- Industry and occupation averages are hidden where there are fewer than 30 respondents.

## Privacy

The dashboard uses grouped categories only and does not show individual responses. Gender is not offered as a filter, to avoid unnecessary disclosure of demographic detail.

## Tools and attribution

- **Tools:** Python 3 (pandas, NumPy) in Jupyter Notebook; Power BI Desktop with DAX.
- **Data and brief:** supplied by AnalystLab Africa.
- **AI assistance:** Claude (Anthropic) was used as an AI assistant for guidance on Python scripts, DAX measures, dashboard layout and the drafting of this documentation. The scripts were run and the dashboard was built and checked by the author, and the numbers in the deliverables were reproduced from her data.
