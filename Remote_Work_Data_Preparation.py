"""
Remote Work Trends, Employee Experience and Productivity Analysis
AnalystLab Africa Experience Lab Internship Programme | Week 7 | Track A: Data Analytics
Author: Stephanie Georgewill Alaye

Data preparation script (Steps 1 to 5), run in order.

Input files (same folder as this script or notebook):
    2020_rws.csv, 2021_rws.csv

Main outputs:
    clean_2020.csv, clean_2021.csv, clean_combined_common.csv
    barriers_2020_*, aspects_2020_*, colleague_barriers_2021_*, barrier_change_2021_long.csv
    data_dictionary.csv, cleaning_log.csv, category_profile.csv, numeric_summary.csv
    python_validation_kpis.csv

Each step reads the files written by the step before it.
"""


# ====================================================================================================
# STEP 1: Inspect the two survey files
# ====================================================================================================

import pandas as pd

# ---------- 1. Load ----------
df20 = pd.read_csv("2020_rws.csv", encoding="utf-8-sig")
df21 = pd.read_csv("2021_rws.csv", encoding="utf-8-sig")

# ---------- 2. Shape, duplicates, Response ID ----------
for name, df in [("2020", df20), ("2021", df21)]:
    print(f"\n=== {name} ===")
    print("Shape:", df.shape)
    print("Duplicate rows:", df.duplicated().sum())
    rid = [c for c in df.columns if "response" in c.lower() and "id" in c.lower()]
    print("ID column:", rid)
    if rid:
        print("Duplicate IDs:", df[rid[0]].duplicated().sum())

# ---------- 3. Column comparison ----------
c20, c21 = set(df20.columns), set(df21.columns)
print("\nExact-name matches:", len(c20 & c21))
print("Only in 2020:", len(c20 - c21))
print("Only in 2021:", len(c21 - c20))

# ---------- 4. Missing values (worst first) ----------
for name, df in [("2020", df20), ("2021", df21)]:
    miss = (df.isna().mean() * 100).round(1).sort_values(ascending=False)
    miss.head(25).to_csv(f"missing_{name}.csv")
    print(f"\n{name} top missing %:\n", miss.head(10))

# ---------- 5. Export column lists ----------
pd.DataFrame({"column": df20.columns}).to_csv("columns_2020.csv", index=False)
pd.DataFrame({"column": df21.columns}).to_csv("columns_2021.csv", index=False)

print("\nStep 1 complete: column lists saved.")


# ====================================================================================================
# STEP 2: Rename columns, add survey_year, build data dictionary and profiles
# ====================================================================================================

import pandas as pd

# ---------- 1. Load (utf-8-sig removes the hidden symbol before 'Response ID') ----------
def load(path):
    try:
        return pd.read_csv(path, encoding="utf-8-sig")
    except UnicodeDecodeError:
        return pd.read_csv(path, encoding="cp1252")

df20 = load("2020_rws.csv")
df21 = load("2021_rws.csv")
print("Loaded:", df20.shape, df21.shape)

# ---------- 2. Short column names (by position, from your column lists) ----------
names20 = (
    ["response_id", "birth_year", "gender", "industry", "industry_detailed",
     "occupation", "occupation_detailed", "org_size", "manages_people",
     "household", "job_tenure", "metro_regional", "rw_time_last_year"]
    + [f"agree_last_year_{k}" for k in
       ["encouraged", "well_prepared", "common", "easy_permission", "collaborate", "recommend"]]
    + ["rw_pref_last_year", "rw_time_last_3m"]
    + [f"agree_3m_{k}" for k in
       ["encouraged", "well_prepared", "common", "easy_permission", "collaborate", "recommend"]]
    + ["rw_pref_last_3m", "rw_pref_post_covid",
       "likely_employer_encourage", "likely_employer_changes", "likely_more_choice",
       "productivity_remote"]
    + [f"hrs_workplace_{k}" for k in ["commute", "working", "personal_family", "caring"]]
    + [f"hrs_remote_{k}" for k in ["commute", "working", "personal_family", "caring"]]
    + [f"barrier_{t}_blk{b:02d}" for b in range(1, 11) for t in ["most", "least"]]
    + [f"aspect_{t}_blk{b:02d}" for b in range(1, 7) for t in ["best", "worst"]]
)

barriers21 = ["caring", "connectivity", "software_systems", "collaboration", "poor_management",
              "it_equipment", "isolation", "extra_costs", "cyber_security", "tasks_not_remote",
              "workspace", "motivation", "mgmt_discourages", "living_situation",
              "lack_skills", "health_safety"]

names21 = (
    ["response_id", "birth_year", "gender", "job_tenure", "industry", "occupation",
     "org_size", "household", "metro_regional",
     "rw_time_q4_2020", "rw_pref_q4_2020", "rw_time_this_year", "rw_pref_this_year",
     "rw_pref_post_covid", "policy_changed", "hybrid_past_6m", "hybrid_freq_actual",
     "hybrid_freq_preferred", "policy_requires_attendance", "policy_required_share",
     "policy_suits_me", "policy_choose_amount", "policy_choose_days", "policy_manager_discretion",
     "policy_feeling"]
    + [f"agree_6m_{k}" for k in
       ["encouraged", "well_prepared", "common", "easy_permission", "collaborate",
        "reduces_promotion", "regular_breaks"]]
    + ["rw_positive_negative_employer", "most_supportive_of_rw",
       "likely_employer_encourage", "likely_employer_changes", "likely_more_choice"]
    + [f"hrs_workplace_{k}" for k in ["commute", "working", "caring", "personal_family", "sleep"]]
    + [f"hrs_remote_{k}" for k in ["commute", "working", "caring", "personal_family", "sleep"]]
    + ["paycut_interest", "paycut_max_pct"]
    + [f"barrier_change_{k}" for k in barriers21]
    + [f"colleague_barrier_{t}_blk{b:02d}" for b in range(1, 15) for t in ["biggest", "smallest"]]
    + ["wellbeing_feel_better_remote", "wellbeing_more_active", "wellbeing_feel_better_see_colleagues",
       "manages_people", "reports_work_remotely",
       "mgr_discretion", "mgr_retain", "mgr_recruit", "mgr_team_works_well",
       "mgr_easy_manage", "mgr_easy_manage_poor", "mgr_well_prepared",
       "mgr_results_focus", "mgr_easy_contact",
       "productivity_remote", "productivity_reports_remote"]
)

assert len(names20) == df20.shape[1], f"2020: {len(names20)} names vs {df20.shape[1]} columns"
assert len(names21) == df21.shape[1], f"2021: {len(names21)} names vs {df21.shape[1]} columns"

# ---------- 3. Data dictionary (keeps the original question text) ----------
def tidy(text):
    return " ".join(str(text).split())

dict20 = pd.DataFrame({"survey_year": 2020, "new_name": names20,
                       "original_question": [tidy(c) for c in df20.columns],
                       "dtype": [str(t) for t in df20.dtypes],
                       "pct_missing": (df20.isna().mean() * 100).round(1).values})
dict21 = pd.DataFrame({"survey_year": 2021, "new_name": names21,
                       "original_question": [tidy(c) for c in df21.columns],
                       "dtype": [str(t) for t in df21.dtypes],
                       "pct_missing": (df21.isna().mean() * 100).round(1).values})
pd.concat([dict20, dict21]).to_csv("data_dictionary.csv", index=False)

# ---------- 4. Rename, add survey_year, save ----------
df20.columns = names20
df21.columns = names21
df20.insert(0, "survey_year", 2020)
df21.insert(0, "survey_year", 2021)
df20.to_csv("rws_2020_renamed.csv", index=False)
df21.to_csv("rws_2021_renamed.csv", index=False)

# ---------- 5. Profile the answer categories (needed before standardising) ----------
rows = []
for year, df in [(2020, df20), (2021, df21)]:
    for col in df.columns:
        if col in ("survey_year", "response_id"):
            continue
        if df[col].nunique(dropna=True) <= 30:
            vc = df[col].value_counts(dropna=False)
            for value, n in vc.items():
                rows.append([year, col, "(blank)" if pd.isna(value) else value,
                             n, round(n / len(df) * 100, 1)])
pd.DataFrame(rows, columns=["survey_year", "column", "value", "count", "pct_of_all"]) \
    .to_csv("category_profile.csv", index=False)

# Numeric columns (hours, pay cut): min / max / mean
num_rows = []
for year, df in [(2020, df20), (2021, df21)]:
    for col in df.select_dtypes("number").columns:
        if col in ("survey_year", "birth_year"):
            continue
        s = df[col]
        num_rows.append([year, col, s.count(), s.min(), s.max(), round(s.mean(), 2)])
pd.DataFrame(num_rows, columns=["survey_year", "column", "n", "min", "max", "mean"]) \
    .to_csv("numeric_summary.csv", index=False)

print("Step 2 complete: data_dictionary.csv, category_profile.csv and numeric_summary.csv saved.")


# ====================================================================================================
# STEP 3: Clean and standardise
# ====================================================================================================

import re
import numpy as np
import pandas as pd

NA = dict(keep_default_na=False, na_values=[""])
df20 = pd.read_csv("rws_2020_renamed.csv", **NA)
df21 = pd.read_csv("rws_2021_renamed.csv", **NA)
dd = pd.read_csv("data_dictionary.csv", **NA)
print("Loaded:", df20.shape, df21.shape)

log = []
def note(step, detail, count=""):
    log.append({"step": step, "detail": detail, "count": count})

def tidy(x):
    return " ".join(str(x).split()) if pd.notna(x) else x

# ---------- 1. Unique respondent key (Response ID is NOT shared across years) ----------
for df in (df20, df21):
    df["respondent_key"] = df["survey_year"].astype(str) + "-" + df["response_id"].astype(str)
note("respondent_key", "survey_year + response_id; years are separate samples", len(df20) + len(df21))

# ---------- 2. Tidy text in all text columns (extra spaces) ----------
for df in (df20, df21):
    for c in df.select_dtypes(exclude="number").columns:
        df[c] = df[c].map(tidy)

# ---------- 3. Standardise labels that differ between years ----------
def fix_gender(v):
    if pd.isna(v): return v
    return "Prefer not to say" if "rather not say" in v.lower() else v

def fix_industry(v):
    if pd.isna(v): return v
    if v != "Other Services" and v.endswith(" Services"):
        return v[: -len(" Services")]
    return v

def fix_org(v):
    if pd.isna(v): return v
    return "Sole trader / only employee" if v.startswith("I am") else v

for df in (df20, df21):
    df["gender"] = df["gender"].map(fix_gender)
    df["industry"] = df["industry"].map(fix_industry)
    df["org_size"] = df["org_size"].map(fix_org)
note("labels", "gender, industry (' Services' suffix) and org_size labels aligned across years")

# ---------- 4. Age group ----------
bins = [14, 24, 34, 44, 54, 64, 100]
labels = ["15-24", "25-34", "35-44", "45-54", "55-64", "65+"]
for df in (df20, df21):
    age = df["survey_year"] - df["birth_year"]
    bad = (age < 15) | (age > 90)
    note("age", f"{int(df['survey_year'].iloc[0])}: implausible ages set to blank", int(bad.sum()))
    df["age"] = age.where(~bad)
    df["age_group"] = pd.cut(df["age"], bins=bins, labels=labels).astype(object)

# ---------- 5. Remote-time answers -> numeric % and band ----------
def time_pct(v):
    if pd.isna(v): return np.nan
    s = str(v).lower()
    if s.startswith(("rarely", "i would not", "i would prefer not")): return 0
    if s.startswith("less than 10"): return 5
    m = re.match(r"(\d+)%", s)
    return int(m.group(1)) if m else np.nan

def time_band(p):
    if pd.isna(p): return np.nan
    if p == 0: return "None"
    if p <= 30: return "Up to 30%"
    if p <= 60: return "40-60%"
    if p <= 90: return "70-90%"
    return "All (100%)"

time_cols = ["rw_time_last_year", "rw_pref_last_year", "rw_time_last_3m", "rw_pref_last_3m",
             "rw_pref_post_covid", "rw_time_q4_2020", "rw_pref_q4_2020", "rw_time_this_year",
             "rw_pref_this_year", "hybrid_freq_actual", "hybrid_freq_preferred", "policy_required_share"]
for df in (df20, df21):
    for c in time_cols:
        if c in df.columns:
            df[c + "_pct"] = df[c].map(time_pct)
            df[c + "_band"] = df[c + "_pct"].map(time_band)
            unmapped = int((df[c].notna() & df[c + "_pct"].isna()).sum())
            if unmapped:
                note("remote_time", f"{c}: answers not recognised", unmapped)
note("remote_time", "'Rarely or never' and 'would not prefer' = 0; 'Less than 10%' = 5; others = stated %")

# ---------- 6. Agreement / likelihood / positivity scales -> score 1-5 ----------
likert = {
    "strongly disagree": 1, "somewhat disagree": 2, "neither agree nor disagree": 3,
    "somewhat agree": 4, "strongly agree": 5,
    "very unlikely": 1, "somewhat unlikely": 2, "neither unlikely or likely": 3,
    "somewhat likely": 4, "very likely": 5,
    "strongly negative": 1, "somewhat negative": 2, "neither positive nor negative": 3,
    "somewhat positive": 4, "strongly positive": 5,
}
scale_prefixes = ("agree_", "likely_", "policy_suits", "policy_choose", "policy_manager",
                  "policy_feeling", "rw_positive", "wellbeing_", "mgr_")
for df in (df20, df21):
    yr = int(df["survey_year"].iloc[0])
    for c in [c for c in df.columns if c.startswith(scale_prefixes)]:
        df[c + "_score"] = df[c].str.lower().map(likert)
        unmapped = df.loc[df[c].notna() & df[c + "_score"].isna(), c].unique()
        if len(unmapped):
            note("scales", f"{yr} {c}: unrecognised answers {list(unmapped)[:3]}", len(unmapped))
note("scales", "Scores 1-5 (1 = most negative). 2020 'likely' items use an agree scale; 2021 uses a likely scale")

# ---------- 7. Productivity: text -> % change and group ----------
def prod_pct(v):
    if pd.isna(v): return np.nan
    s = str(v)
    if "about same" in s: return 0
    m = re.search(r"(\d+)% (more|less)", s)
    if not m: return np.nan
    return int(m.group(1)) * (1 if m.group(2) == "more" else -1)

def prod_group(p):
    if pd.isna(p): return np.nan
    return "More productive" if p > 0 else ("Less productive" if p < 0 else "About the same")

for df in (df20, df21):
    for c in [c for c in ("productivity_remote", "productivity_reports_remote") if c in df.columns]:
        df[c + "_pct"] = df[c].map(prod_pct)
        df[c + "_group"] = df[c + "_pct"].map(prod_group)
note("productivity", "Self-reported % change; '50% (or more/less)' is a capped answer. Perceived, not measured")

# ---------- 8. Hours: remove impossible values ----------
for df in (df20, df21):
    yr = int(df["survey_year"].iloc[0])
    for c in [c for c in df.columns if c.startswith("hrs_") and not c.endswith(("_pct", "_band"))]:
        bad = (df[c] < 0) | (df[c] > 24)
        if bad.any():
            note("hours", f"{yr} {c}: values below 0 or above 24 set to blank", int(bad.sum()))
        df[c] = df[c].where(~bad)

for yr, df, acts in [(2020, df20, ["commute", "working", "personal_family", "caring"]),
                     (2021, df21, ["commute", "working", "personal_family", "caring", "sleep"])]:
    for setting in ("workplace", "remote"):
        tot = df[[f"hrs_{setting}_{a}" for a in acts]].sum(axis=1, min_count=len(acts))
        note("hours", f"{yr} {setting}: day total above 24 hours (kept, flagged)", int((tot > 24).sum()))
        df[f"hrs_{setting}_total_flag"] = np.where(tot > 24, "Over 24h", "OK")

# ---------- 9. Pay cut: stored as a fraction (0-1) -> percent ----------
yes = df21["paycut_interest"].eq("Yes")
df21["paycut_max_pct"] = df21["paycut_max_pct"] * 100
note("paycut", "paycut_max_pct multiplied by 100. Only people interested (Yes) answered", int(yes.sum()))
note("paycut", "answers above 50% (kept, flagged)", int((df21["paycut_max_pct"] > 50).sum()))

# ---------- 10. Missing-answer checks (blank = not asked, not 'No') ----------
def check(label, mask_blank, mask_expected):
    same = int((mask_blank & mask_expected).sum())
    note("skip_check", f"{label}: blank={int(mask_blank.sum())}, expected-not-asked={int(mask_expected.sum())}, overlap={same}")

check("2020 agree_last_year blank vs 'Rarely or never' last year",
      df20["agree_last_year_encouraged"].isna(), df20["rw_time_last_year"].str.startswith("Rarely", na=False))
check("2020 agree_3m blank vs 'Rarely or never' last 3 months",
      df20["agree_3m_encouraged"].isna(), df20["rw_time_last_3m"].str.startswith("Rarely", na=False))
check("2020 post-COVID preference blank vs manages_people blank",
      df20["rw_pref_post_covid"].isna(), df20["manages_people"].isna())
check("2021 hybrid frequency blank vs hybrid_past_6m = No",
      df21["hybrid_freq_actual"].isna(), df21["hybrid_past_6m"].eq("No"))
check("2021 required share blank vs attendance policy not 'Yes'",
      df21["policy_required_share"].isna(), ~df21["policy_requires_attendance"].eq("Yes"))
check("2021 manager statements blank vs not (manager whose staff work remotely)",
      df21["mgr_retain"].isna(), ~(df21["manages_people"].eq("Yes") & df21["reports_work_remotely"].eq("Yes")))
check("2021 manager productivity blank vs non-managers",
      df21["productivity_reports_remote_pct"].isna(), df21["manages_people"].eq("No"))

# ---------- 11. Barrier-style questions -> long format and best-worst scores ----------
header = dict(zip(dd["new_name"] + "|" + dd["survey_year"].astype(str), dd["original_question"]))

def options_of(col, year):
    text = header[f"{col}|{year}"]
    tail = text.rpartition(" - ")[2]
    return list(dict.fromkeys(tidy(o) for o in tail.split(";") if o.strip()))

def stack_blocks(df, year, first, second, n_blocks, first_label, second_label, name, sens=None, sens_tag=""):
    rows, obs = [], {}
    for b in range(1, n_blocks + 1):
        for label, pre in ((first_label, first), (second_label, second)):
            col = f"{pre}_blk{b:02d}"
            sub = df.loc[df[col].notna(), ["respondent_key", "survey_year", col]].copy()
            sub.columns = ["respondent_key", "survey_year", "choice"]
            sub["choice"] = sub["choice"].map(tidy)
            sub["block"], sub["role"] = b, label
            rows.append(sub)
            off = int((~sub["choice"].isin(options_of(col, year))).sum())
            if off:
                note("barrier_blocks", f"{name} block {b} {label}: answers do not match the column header options", off)
            obs[(label, b)] = (set(sub["choice"]), len(sub))
    long = pd.concat(rows, ignore_index=True)
    long.to_csv(f"{name}_long.csv", index=False)

    def scores(blocks, suffix):
        parts = {}
        for label in (first_label, second_label):
            shown = {}
            for b in blocks:
                opts, n = obs[(label, b)]
                for o in opts:
                    shown[o] = shown.get(o, 0) + n
            picks = long[(long["role"] == label) & long["block"].isin(list(blocks))]["choice"].value_counts()
            parts[label] = (shown, picks)
        sc = pd.DataFrame({"option": sorted(set(parts[first_label][0]) | set(parts[second_label][0]))})
        for label in (first_label, second_label):
            shown, picks = parts[label]
            sc[f"{label}_picks"] = sc["option"].map(picks).fillna(0).astype(int)
            sc[f"{label}_shown"] = sc["option"].map(shown).fillna(0).astype(int)
            sc[f"{label}_rate_pct"] = (sc[f"{label}_picks"] / sc[f"{label}_shown"].replace(0, np.nan) * 100).round(1)
        sc["net_score_pct"] = (sc[f"{first_label}_rate_pct"] - sc[f"{second_label}_rate_pct"]).round(1)
        sc.sort_values("net_score_pct", ascending=False).to_csv(f"{name}{suffix}_scores.csv", index=False)

    scores(range(1, n_blocks + 1), "")
    if sens:
        scores(sens, sens_tag)

stack_blocks(df20, 2020, "barrier_most", "barrier_least", 10, "most", "least", "barriers_2020",
             sens=range(1, 8), sens_tag="_blocks1to7")
stack_blocks(df20, 2020, "aspect_best", "aspect_worst", 6, "best", "worst", "aspects_2020")
stack_blocks(df21, 2021, "colleague_barrier_biggest", "colleague_barrier_smallest", 14,
             "biggest", "smallest", "colleague_barriers_2021")
note("barrier_blocks", "Each block shows a subset of options; rate = picks / times shown (options taken from the answers actually given)")

# 2021 barrier improved / worsened (long)
change_score = {"significantly improved": 2, "somewhat improved": 1, "stayed about the same": 0,
                "somewhat worsened": -1, "significantly worsened": -2}
cols = [c for c in df21.columns if c.startswith("barrier_change_")]
long = df21.melt(id_vars=["respondent_key", "survey_year"], value_vars=cols,
                 var_name="barrier", value_name="response")
long["barrier"] = long["barrier"].str.replace("barrier_change_", "", regex=False)
long["applies"] = np.where(long["response"].eq("Not a barrier for me"), "Not a barrier", "Barrier")
long["change_score"] = long["response"].str.lower().map(change_score)
long.to_csv("barrier_change_2021_long.csv", index=False)
note("barrier_change", "'Not a barrier for me' kept separate (score blank, not 0)")

# ---------- 12. Occupation lists (2021 occupation and 2020 detailed were not in the profile) ----------
occ = pd.concat([
    df20["occupation"].value_counts().rename_axis("value").reset_index(name="count").assign(source="2020 occupation"),
    df20["occupation_detailed"].value_counts().rename_axis("value").reset_index(name="count").assign(source="2020 occupation_detailed"),
    df21["occupation"].value_counts().rename_axis("value").reset_index(name="count").assign(source="2021 occupation"),
])
occ.to_csv("occupation_values.csv", index=False)

# ---------- 13. Save ----------
df20.to_csv("clean_2020.csv", index=False)
df21.to_csv("clean_2021.csv", index=False)

common = ["respondent_key", "survey_year", "response_id", "birth_year", "age", "age_group", "gender",
          "industry", "org_size", "household", "job_tenure", "metro_regional", "manages_people",
          "rw_pref_post_covid", "rw_pref_post_covid_pct", "rw_pref_post_covid_band",
          "likely_employer_encourage", "likely_employer_encourage_score",
          "likely_employer_changes", "likely_employer_changes_score",
          "likely_more_choice", "likely_more_choice_score",
          "productivity_remote", "productivity_remote_pct", "productivity_remote_group"]
common += [f"hrs_{s}_{a}" for s in ("workplace", "remote") for a in ("commute", "working", "personal_family", "caring")]
support = ["encouraged", "well_prepared", "common", "easy_permission", "collaborate"]
a20, a21 = df20.copy(), df21.copy()
for k in support:
    a20[f"support_{k}"], a20[f"support_{k}_score"] = a20[f"agree_3m_{k}"], a20[f"agree_3m_{k}_score"]
    a21[f"support_{k}"], a21[f"support_{k}_score"] = a21[f"agree_6m_{k}"], a21[f"agree_6m_{k}_score"]
a20["support_ref_period"], a21["support_ref_period"] = "Last 3 months", "Last 6 months"
extra = ["support_ref_period"] + [f"support_{k}{s}" for k in support for s in ("", "_score")]
pd.concat([a20[common + extra], a21[common + extra]], ignore_index=True).to_csv("clean_combined_common.csv", index=False)

pd.DataFrame(log).to_csv("cleaning_log.csv", index=False)
print("Step 3 complete: clean files, cleaning_log.csv and barrier tables saved.")


# ====================================================================================================
# STEP 4: Occupation (split and align major group and sub-group)
# ====================================================================================================

import pandas as pd

NA = dict(keep_default_na=False, na_values=[""])
c20 = pd.read_csv("clean_2020.csv", **NA)
c21 = pd.read_csv("clean_2021.csv", **NA)
comb = pd.read_csv("clean_combined_common.csv", **NA)

# 2020: 'occupation' is the major group and 'occupation_detailed' the sub-group.
# 2021: 'occupation' holds both, as "Major group - Sub-group".
c20["occupation_major"] = c20["occupation"]
c20["occupation_sub"] = c20["occupation_detailed"]

parts = c21["occupation"].str.split(" - ", n=1, expand=True)
c21["occupation_major"] = parts[0].str.replace(r" workers$", "", regex=True)
c21["occupation_sub"] = parts[1].str.replace(r" Workers$", "", regex=True)

# ---------- Checks ----------
print("2021 major groups not found in 2020:", sorted(set(c21["occupation_major"].dropna()) - set(c20["occupation_major"].dropna())))
print("2021 sub-groups not in 2020:", sorted(set(c21["occupation_sub"].dropna()) - set(c20["occupation_sub"].dropna())))
print("2020 sub-groups not in 2021:", sorted(set(c20["occupation_sub"].dropna()) - set(c21["occupation_sub"].dropna())))
print("Blank occupation_major  2020:", int(c20["occupation_major"].isna().sum()), " 2021:", int(c21["occupation_major"].isna().sum()))

# ---------- Save ----------
c20.to_csv("clean_2020.csv", index=False)
c21.to_csv("clean_2021.csv", index=False)

comb = comb.drop(columns=[c for c in ("occupation_major", "occupation_sub") if c in comb.columns])
occ = pd.concat([c20[["respondent_key", "occupation_major", "occupation_sub"]],
                 c21[["respondent_key", "occupation_major", "occupation_sub"]]])
comb = comb.merge(occ, on="respondent_key", how="left")
comb.to_csv("clean_combined_common.csv", index=False)

print("Combined rows:", len(comb), "| rows by year:", comb["survey_year"].value_counts().to_dict())
print("Step 4 complete: occupation_major and occupation_sub added to all three clean files.")


# ====================================================================================================
# STEP 5: Dashboard tables and independent validation KPIs
# ====================================================================================================

import numpy as np
import pandas as pd

NA = dict(keep_default_na=False, na_values=[""])
c20 = pd.read_csv("clean_2020.csv", **NA)
c21 = pd.read_csv("clean_2021.csv", **NA)
comb = pd.read_csv("clean_combined_common.csv", **NA)
assert comb["respondent_key"].is_unique, "respondent_key should be unique"

# ---------- 1. Reported vs preferred remote time, same period within each survey ----------
cols = ["respondent_key", "rw_time_recent_pct", "rw_time_recent_band",
        "rw_pref_recent_pct", "rw_pref_recent_band"]
r20 = c20[["respondent_key", "rw_time_last_3m_pct", "rw_time_last_3m_band",
           "rw_pref_last_3m_pct", "rw_pref_last_3m_band"]].copy()
r21 = c21[["respondent_key", "rw_time_this_year_pct", "rw_time_this_year_band",
           "rw_pref_this_year_pct", "rw_pref_this_year_band"]].copy()
r20.columns, r21.columns = cols, cols
r20["rw_recent_period"] = "2020 survey: last 3 months"
r21["rw_recent_period"] = "2021 survey: this year so far"
recent = pd.concat([r20, r21], ignore_index=True)

comb = comb.drop(columns=[c for c in list(recent.columns) + ["pref_gap_pts", "pref_vs_reported", "works_remotely_recent"]
                          if c != "respondent_key" and c in comb.columns])
comb = comb.merge(recent, on="respondent_key", how="left")

gap = comb["rw_pref_recent_pct"] - comb["rw_time_recent_pct"]
comb["pref_gap_pts"] = gap
comb["pref_vs_reported"] = pd.Series(np.where(gap > 0, "Wants more remote",
                                     np.where(gap < 0, "Wants less remote", "Same as reported")),
                                     index=comb.index).where(gap.notna())
comb["works_remotely_recent"] = pd.Series(np.where(comb["rw_time_recent_pct"] > 0, "Yes", "No"),
                                          index=comb.index).where(comb["rw_time_recent_pct"].notna())
comb.to_csv("clean_combined_common.csv", index=False)
print("Combined rows:", len(comb), "| columns:", comb.shape[1])

# ---------- 2. Exposure tables: one row per person x block x option shown ----------
def exposure(long_file, out_file):
    L = pd.read_csv(long_file, **NA)
    parts = []
    for (role, block), g in L.groupby(["role", "block"]):
        options = pd.DataFrame({"option": sorted(g["choice"].unique())})
        grid = g[["respondent_key", "survey_year", "choice"]].merge(options, how="cross")
        grid["picked"] = (grid["choice"] == grid["option"]).astype(int)
        grid["role"], grid["block"] = role, block
        parts.append(grid[["respondent_key", "survey_year", "block", "role", "option", "picked"]])
    out = pd.concat(parts, ignore_index=True)
    out.to_csv(out_file, index=False)
    print(out_file, "rows:", len(out))
    return out

bar = exposure("barriers_2020_long.csv", "barriers_2020_exposure.csv")
exposure("aspects_2020_long.csv", "aspects_2020_exposure.csv")
exposure("colleague_barriers_2021_long.csv", "colleague_barriers_2021_exposure.csv")

# Consistency check against the Step 3 scores file (should match)
sc = pd.read_csv("barriers_2020_scores.csv")
chk = bar.groupby(["option", "role"])["picked"].mean().unstack() * 100
diff = (chk["most"] - sc.set_index("option")["most_rate_pct"]).abs().max()
print("Barrier check: biggest difference from Step 3 'most' rates (points):", round(float(diff), 2))

# ---------- 3. Independent KPI numbers (to compare with Power BI later) ----------
rows = []
def add(year, kpi, num=None, den=None, value=None):
    if value is None:
        value = round(num / den * 100, 1) if den else np.nan
    rows.append({"survey_year": year, "kpi": kpi, "numerator": num, "denominator": den, "value": value})

for year in (2020, 2021):
    d = comb[comb["survey_year"] == year]
    add(year, "Respondents", value=len(d))
    t, p = d["rw_time_recent_pct"], d["rw_pref_recent_pct"]
    add(year, "Working remotely in recent period (%)", int((t > 0).sum()), int(t.notna().sum()))
    add(year, "Average reported remote time (% of time)", value=round(t.mean(), 1))
    add(year, "Average preferred remote time (% of time)", value=round(p.mean(), 1))
    for label in ("Wants more remote", "Wants less remote"):
        add(year, f"{label} than reported (%)", int((d["pref_vs_reported"] == label).sum()), int(d["pref_vs_reported"].notna().sum()))
    pc = d["rw_pref_post_covid_pct"]
    add(year, "Post-COVID preference 50% or more remote (%)", int((pc >= 50).sum()), int(pc.notna().sum()))
    for g in ("More productive", "About the same", "Less productive"):
        add(year, f"Self-reported productivity: {g} (%)", int((d["productivity_remote_group"] == g).sum()), int(d["productivity_remote_group"].notna().sum()))
    s = d["support_encouraged_score"]
    add(year, "Organisation encouraged remote work: agree (%)", int((s >= 4).sum()), int(s.notna().sum()))
    m = d["likely_more_choice_score"]
    add(year, "More choice after COVID: agree/likely (%)", int((m >= 4).sum()), int(m.notna().sum()))

kpi = pd.DataFrame(rows)
kpi.to_csv("python_validation_kpis.csv", index=False)
print(kpi.to_string(index=False))
print("Step 5 complete: python_validation_kpis.csv saved.")
