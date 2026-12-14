"""Data cleaning, civic KPIs, risk scoring, and neighborhood analysis."""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd

REQUIRED_COLUMNS = {
    "request_id", "created_at", "neighborhood", "issue_type",
    "priority", "status", "resolution_days"
}
PRIORITY_WEIGHT = {"Low": 1, "Medium": 2, "High": 3, "Critical": 4}

def load_requests(path: str | Path) -> pd.DataFrame:
    """Load and validate requests; normalize types and remove duplicate IDs."""
    df = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")
    df = df.copy()
    df = df.drop_duplicates(subset="request_id", keep="first")
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    df["resolution_days"] = pd.to_numeric(df["resolution_days"], errors="coerce")
    for col in ["neighborhood", "issue_type", "priority", "status"]:
        df[col] = df[col].astype("string").str.strip()
    df["neighborhood"] = df["neighborhood"].fillna("Unknown").replace("", "Unknown")
    df["status"] = df["status"].str.title()
    df["priority"] = df["priority"].str.title()
    df["issue_type"] = df["issue_type"].fillna("Unknown")
    df = df.dropna(subset=["created_at"])
    df["is_open"] = df["status"].eq("Open")
    df["priority_weight"] = df["priority"].map(PRIORITY_WEIGHT).fillna(1).astype(int)
    # A transparent urgency proxy: priority + age. It is not a prediction of harm.
    latest_date = df["created_at"].max()
    age_days = (latest_date - df["created_at"]).dt.days.clip(lower=0)
    df["age_days"] = age_days
    df["risk_score"] = (
        df["priority_weight"] * 15
        + np.minimum(age_days, 60) * 0.5
        + df["is_open"].astype(int) * 20
    ).clip(0, 100).round(1)
    df["month"] = df["created_at"].dt.to_period("M").astype(str)
    return df.reset_index(drop=True)

def calculate_kpis(df: pd.DataFrame) -> dict:
    """Calculate headline operational metrics with safe empty-data behavior."""
    total = len(df)
    resolved = df["status"].eq("Resolved")
    open_mask = df["status"].eq("Open")
    valid_resolution = df.loc[resolved, "resolution_days"].dropna()
    return {
        "total_requests": int(total),
        "open_requests": int(open_mask.sum()),
        "resolved_requests": int(resolved.sum()),
        "resolution_rate_pct": round(float(resolved.mean() * 100), 1) if total else 0.0,
        "avg_resolution_days": round(float(valid_resolution.mean()), 1) if len(valid_resolution) else None,
        "high_priority_open": int((open_mask & df["priority"].isin(["High", "Critical"])).sum()),
        "neighborhoods_covered": int(df["neighborhood"].nunique()),
    }

def neighborhood_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Rank neighborhoods by open workload and high-priority unresolved cases."""
    summary = (df.groupby("neighborhood", dropna=False)
        .agg(total_requests=("request_id", "count"),
             open_requests=("is_open", "sum"),
             high_priority_open=("priority", lambda s: int(((s.isin(["High","Critical"])) & df.loc[s.index, "is_open"]).sum())),
             resolution_rate_pct=("status", lambda s: round((s.eq("Resolved").mean() * 100), 1)))
        .reset_index())
    return summary.sort_values(["high_priority_open", "open_requests"], ascending=False).reset_index(drop=True)

def monthly_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Return monthly request counts and resolution counts."""
    if df.empty:
        return pd.DataFrame(columns=["month", "requests", "resolved"])
    return (df.groupby("month")
        .agg(requests=("request_id", "count"),
             resolved=("status", lambda s: int(s.eq("Resolved").sum())))
        .reset_index().sort_values("month"))

def priority_queue(df: pd.DataFrame, limit: int = 15) -> pd.DataFrame:
    """Return open requests ordered by transparent urgency score."""
    columns = ["request_id", "created_at", "neighborhood", "issue_type",
               "priority", "age_days", "risk_score"]
    return (df.loc[df["is_open"], columns]
        .sort_values(["risk_score", "age_days"], ascending=False)
        .head(limit).reset_index(drop=True))

def build_insights(df: pd.DataFrame) -> list[str]:
    """Generate concise, data-derived observations without causal claims."""
    if df.empty:
        return ["No valid requests found. Check the input dataset."]
    k = calculate_kpis(df)
    areas = neighborhood_summary(df)
    issues = df.loc[df["is_open"], "issue_type"].value_counts()
    insights = [
        f"{k['open_requests']:,} of {k['total_requests']:,} requests are currently open ({100-k['resolution_rate_pct']:.1f}% of recorded requests)."
    ]
    if not areas.empty:
        top = areas.iloc[0]
        insights.append(f"{top['neighborhood']} has the largest combined unresolved-priority workload: {int(top['high_priority_open'])} high/critical and {int(top['open_requests'])} open requests.")
    if not issues.empty:
        insights.append(f"{issues.index[0]} is the most common issue type among open requests ({int(issues.iloc[0])} cases).")
    if k["avg_resolution_days"] is not None:
        insights.append(f"Average recorded resolution time for resolved requests is {k['avg_resolution_days']} days.")
    insights.append("Risk scores are triage aids based on priority, age, and open status—not predictions of safety impact.")
    return insights
