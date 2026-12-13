"""Compare two private Excel extracts. Only group totals leave memory."""
import sqlite3
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUTCOMES = ["Fertilization_Success", "Usable_Embryo"]
FIELDS = ["Record_ID", "Selection_Time_Seconds", *OUTCOMES]


EXTRA = ["Selection_Date", "Oocyte_ID", "Day3_Grade", "Day5_Blastocyst_Grade"]


def load(path, sheet, extra=()):
    frame = pd.read_excel(path, sheet_name=sheet, usecols=FIELDS + list(extra))
    ids = frame["Record_ID"].astype("string").str.strip()
    if ids.isna().any() or ids.eq("").any() or not ids.is_unique:
        raise ValueError("Expected one nonempty ID per row")
    if not frame[OUTCOMES].isin([0, 1]).all().all():
        raise ValueError("Both outcome flags must be complete and binary")
    if frame.Selection_Time_Seconds.isna().any():
        raise ValueError("Missing selection times require separate review")
    if extra:
        dates = pd.to_datetime(frame.pop("Selection_Date"))
        if dates.isna().any() or frame.Oocyte_ID.isna().any():
            raise ValueError("Missing dates or oocyte IDs")
        frame["period"] = dates.dt.to_period("Q").astype(str)
    return frame.assign(Record_ID=ids)


def compare(source, updated):
    original = source.set_index("Record_ID")
    revised = updated.set_index("Record_ID")
    if not revised.index.isin(original.index).all():
        raise ValueError("Updated workbook contains unknown IDs")
    shared = original.loc[revised.index]
    if not shared[OUTCOMES].equals(revised[OUTCOMES]):
        raise ValueError("Outcome changes detected. Review before comparing rates.")
    changes = shared.Selection_Time_Seconds.ne(revised.Selection_Time_Seconds)
    print("Selection times changed on shared IDs:", changes.sum())

    queries = (ROOT / "sql" / "comparison.sql").read_text().split(";")
    with sqlite3.connect(":memory:") as db:
        for name, frame in [("source", source), ("updated", updated)]:
            frame.to_sql(name, db, index=False)
        answers = [pd.read_sql_query(q, db) for q in queries if q.strip()]
    for number, answer in enumerate(answers, 1):
        print(f"Q{number}", answer.to_string(index=False), sep="\n")
    result, excluded, repeats, edits, ranges, grades, day5, rates, quarters = answers
    missing = ~source.Record_ID.isin(updated.Record_ID)
    repeated = source.Oocyte_ID.duplicated(keep=False)
    flags = source.groupby("Oocyte_ID").Fertilization_Success.nunique()
    delta = revised.Selection_Time_Seconds - shared.Selection_Time_Seconds
    changed = delta[changes]
    grade_check = source.Day3_Grade.notna() & source.Fertilization_Success.eq(0)
    fertilized = source.Fertilization_Success.eq(1)
    by_period = missing.groupby(source.period).agg(["size", "sum"])
    checks = [
        excluded.iloc[0].tolist() == [missing.sum(), (missing & repeated).sum(),
                                      (missing & ~repeated).sum()],
        repeats.iloc[0].tolist() == [source.loc[repeated, "Oocyte_ID"].nunique(),
                                     flags.gt(1).sum()],
        edits.iloc[0].tolist() == [len(changed), changed.gt(0).sum(),
                                   changed.min(), changed.max()],
        ranges.outside_range.tolist() == [
            (~x.Selection_Time_Seconds.between(60, 300)).sum() for x in (source, updated)],
        grades.iloc[0].tolist() == [grade_check.sum(), (grade_check & ~missing).sum()],
        day5[["records", "usable"]].values.tolist() ==
        source.groupby(source.Day5_Blastocyst_Grade.notna()).Usable_Embryo.agg(
            ["size", "sum"]).values.tolist(),
        rates.iloc[0].tolist() == [round(source.Usable_Embryo.mean() * 100, 2),
                                    round(source.loc[fertilized, "Usable_Embryo"].mean() * 100, 2)],
        quarters.period.tolist() == by_period.index.tolist(),
        quarters[["records", "excluded"]].values.tolist() == by_period.values.tolist()
    ]
    if not all(checks):
        raise ValueError("SQL and pandas disagree on the quality checks")

    totals = result.set_index("cohort")[["records", "fertilized", "usable"]]
    for name, frame in [("Source", source), ("Updated", updated)]:
        expected = [len(frame), *frame[OUTCOMES].sum().tolist()]
        if totals.loc[name].tolist() != expected:
            raise ValueError("SQL and pandas totals disagree")
    if not totals.loc["Source"].equals(totals.loc["Updated"] + totals.loc["Excluded"]):
        raise ValueError("Group counts failed reconciliation")
    return result, quarters, changed


def plot(result):
    rows = result.set_index("cohort").loc[["Source", "Updated"]]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.3))
    fig.subplots_adjust(top=.65, bottom=.14, left=.11, right=.97, wspace=.42)
    fig.text(.025, .86, "How did the reported rates change?", fontsize=17,
             color="#17324a", weight="bold")
    fig.text(.025, .75, "Percentage of all records in each workbook", color="#53687a")
    for ax, key, label in zip(axes, ["fertilized_pct", "usable_pct"],
                              ["Fertilization", "Usable embryo"]):
        bars = ax.barh(rows.index, rows[key], color=["#375675", "#087f74"], height=.55)
        ax.bar_label(bars, fmt="%.2f%%", padding=5)
        ax.invert_yaxis()
        ax.set_xlim(0, 80)
        ax.set_title(label, loc="left", weight="bold", fontsize=11)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
        ax.set_xticks([0, 20, 40, 60, 80])
    fig.savefig(ROOT / "reports" / "figures" / "rates.png", dpi=160)
    plt.close(fig)


def plot_checks(quarters, changed):
    fig, ax = plt.subplots(figsize=(8, 3.5), layout="constrained")
    bars = ax.bar(quarters.period, quarters.excluded_pct, color="#375675", width=.62)
    ax.bar_label(bars, fmt="%.1f%%", padding=4)
    ax.set_ylim(0, quarters.excluded_pct.max() * 1.25)
    ax.set_ylabel("Excluded records (%)")
    ax.set_title("Share of source records excluded each quarter", loc="left", pad=14)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(ROOT / "reports" / "figures" / "exclusions.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 3.2), layout="constrained")
    ax.hist(changed, bins=range(int(changed.min()), int(changed.max()) + 6, 5), color="#087f74", rwidth=.88)
    ax.set_xlabel("Change in seconds (updated minus original)")
    ax.set_ylabel("Records")
    ax.set_title("Selection time edits on matched records", loc="left", pad=14)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(ROOT / "reports" / "figures" / "edits.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "DataSet"
    source = load(folder / "Sperm_Selection_Dataset_DA.xlsx", "ICSI_Data", EXTRA)
    updated = load(folder / "Sperm_Selection_Updated.xlsx", "Sheet1")
    result, quarters, changed = compare(source, updated)
    result.to_csv(ROOT / "reports" / "summary.csv", index=False)
    plot(result)
    plot_checks(quarters, changed)
