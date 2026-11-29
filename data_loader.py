"""Data loading and executive KPI transformation utilities for CM Helpline reports."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pandas as pd

DEFAULT_PARQUET_PATH = Path(__file__).parent / "data" / "cm_helpline_data.parquet"
DEFAULT_EXCEL_PATH = Path(__file__).parent / "data" / "ComplaintReports_20261129_090029.xlsx"
DEFAULT_DATA_PATH = DEFAULT_PARQUET_PATH if DEFAULT_PARQUET_PATH.exists() else DEFAULT_EXCEL_PATH

STATUS_ORDER = [
    "Closed (Positive Feedback)",
    "Resolved (Feedback Pending)",
    "Special Closed",
    "Special Close Request Raised",
    "Pending Complaints",
]

PENDING_STATUSES = {"Pending Complaints", "Special Close Request Raised"}
DISPOSED_STATUSES = {"Closed (Positive Feedback)", "Special Closed"}

LEVEL_ORDER = ["L1", "L2", "L3", "L4"]

LEVEL_LABELS = {
    "L1": "L1 – Field / Block / ULB",
    "L2": "L2 – District Officer",
    "L3": "L3 – District Collector",
    "L4": "L4 – State Directorate / Sec.",
}


def _parse_tat_days(series: pd.Series) -> pd.Series:
    """Extract numeric day count from strings like '30 Days'."""
    extracted = series.astype(str).str.extract(r"(\d+)", expand=False)
    return pd.to_numeric(extracted, errors="coerce").fillna(0).astype(int)


def _split_category_area(category: str) -> tuple[str, str]:
    """Split category into base scheme name and area type (Rural / Urban / State)."""
    text = str(category).strip()
    if text.endswith("– Rural") or text.endswith("- Rural"):
        return re.sub(r"\s*[–-]\s*Rural$", "", text).strip(), "Rural"
    if text.endswith("– Urban") or text.endswith("- Urban"):
        return re.sub(r"\s*[–-]\s*Urban$", "", text).strip(), "Urban"
    return text, "State / Institutional"


def load_complaint_data(source: Path | str | Any = DEFAULT_DATA_PATH) -> tuple[pd.DataFrame, pd.Timestamp]:
    """Load the CM Helpline dataset (Parquet or Excel) and enrich it with operational metrics."""
    source_str = str(source) if isinstance(source, (str, Path)) else ""
    if source_str.endswith(".parquet") or (isinstance(source, Path) and source.suffix == ".parquet"):
        df = pd.read_parquet(source)
        df["Complaint Date Parsed"] = pd.to_datetime(df["Complaint Date Parsed"])
        df["Mapped Date Parsed"] = pd.to_datetime(df["Mapped Date Parsed"])
        report_date = max(df["Complaint Date Parsed"].max(), df["Mapped Date Parsed"].max())
        if pd.isna(report_date):
            report_date = pd.Timestamp.today().normalize()
        return df, report_date

    df = pd.read_excel(source, engine="openpyxl")
    df.columns = [str(c).strip() for c in df.columns]

    # Parse dates safely
    df["Complaint Date Parsed"] = pd.to_datetime(df["Complaint Date"], format="%d-%m-%Y", errors="coerce")
    df["Mapped Date Parsed"] = pd.to_datetime(df["Mapped Date"], format="%d-%m-%Y", errors="coerce")

    report_date = max(
        df["Complaint Date Parsed"].max(),
        df["Mapped Date Parsed"].max(),
    )
    if pd.isna(report_date):
        report_date = pd.Timestamp.today().normalize()

    # Channel from token prefix
    prefix = df["Token Number"].astype(str).str[:2].str.upper()
    df["Channel"] = prefix.map({"CC": "Call Center (CC)", "WP": "Web Portal (WP)"}).fillna("Other")

    # Scheme base & Rural/Urban split
    split_vals = df["Complaint Category"].map(_split_category_area)
    df["Scheme Base"] = [v[0] for v in split_vals]
    df["Area Type"] = [v[1] for v in split_vals]

    # Clean Officer Level & TAT extraction
    df["Officer Level"] = df["Officer Level"].astype(str).str.strip()
    df["Level Label"] = df["Officer Level"].map(LEVEL_LABELS).fillna(df["Officer Level"])

    tat_l1 = _parse_tat_days(df["L1 , TAT"])
    tat_l2 = _parse_tat_days(df["L2 , TAT"])
    tat_l3 = _parse_tat_days(df["L3 , TAT"])
    tat_l4 = _parse_tat_days(df["L4 , TAT"])

    level_tat_map = {"L1": tat_l1, "L2": tat_l2, "L3": tat_l3, "L4": tat_l4}
    current_tat = pd.Series(0, index=df.index, dtype="int64")
    for lvl, tat_ser in level_tat_map.items():
        mask = df["Officer Level"] == lvl
        current_tat.loc[mask] = tat_ser.loc[mask]
    df["Current TAT (Days)"] = current_tat

    # Aging & escalation metrics relative to report_date
    df["Total Age (Days)"] = (report_date - df["Complaint Date Parsed"]).dt.days.clip(lower=0)
    df["Days at Current Level"] = (report_date - df["Mapped Date Parsed"]).dt.days.clip(lower=0)
    df["Escalation Lag (Days)"] = (df["Mapped Date Parsed"] - df["Complaint Date Parsed"]).dt.days.clip(lower=0)
    df["Days Past TAT"] = df["Days at Current Level"] - df["Current TAT (Days)"]

    # Status groupings
    df["Is Pending"] = df["Status"].isin(PENDING_STATUSES)
    df["Is Disposed"] = df["Status"].isin(DISPOSED_STATUSES)
    df["Is Positive Closed"] = df["Status"] == "Closed (Positive Feedback)"
    df["Is Special Closed"] = df["Status"] == "Special Closed"
    df["Is Feedback Pending"] = df["Status"] == "Resolved (Feedback Pending)"

    def _sla_state(row: pd.Series) -> str:
        if not row["Is Pending"]:
            return "Not Pending"
        if row["Days Past TAT"] > 0:
            return "SLA Breached"
        if row["Days Past TAT"] >= -3:
            return "Critical (<=3d left)"
        return "Within SLA"

    df["SLA Status"] = df.apply(_sla_state, axis=1)
    df["Is SLA Breached"] = df["SLA Status"] == "SLA Breached"

    # Aging buckets for pending analysis
    bins = [-1, 7, 15, 30, 60, 10_000]
    labels = ["0–7 Days", "8–15 Days", "16–30 Days", "31–60 Days", "60+ Days"]
    df["Age Bucket"] = pd.cut(df["Total Age (Days)"], bins=bins, labels=labels)

    # Clean officer strings
    df["Assigned Officer"] = df["Assigned Officer"].fillna("Unassigned").astype(str).str.strip()
    df["Officer Designation"] = df["Officer Designation"].fillna("Unknown").astype(str).str.strip()
    df["District"] = df["District"].fillna("UNKNOWN").astype(str).str.strip()
    df["Complaint Description"] = df["Complaint Description"].fillna("").astype(str)

    # Extract L1 location when available
    df["L1 Location"] = (
        df["L1 (Designation, Location)"]
        .fillna("")
        .astype(str)
        .str.split("–")
        .str[-1]
        .str.strip()
    )

    return df, report_date
