"""Export a concise text report and CSV analysis artifacts."""
from pathlib import Path
import pandas as pd
from .analysis import calculate_kpis, neighborhood_summary, priority_queue, build_insights
from .visualize import create_charts

def generate_report(df: pd.DataFrame, output_dir: str | Path) -> Path:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    kpis = calculate_kpis(df)
    (out / "neighborhood_summary.csv").write_text(
        neighborhood_summary(df).to_csv(index=False), encoding="utf-8")
    (out / "priority_queue.csv").write_text(
        priority_queue(df, limit=100).to_csv(index=False), encoding="utf-8")
    create_charts(df, out)
    lines = [
        "CIVICSIGNAL | CITY SERVICE INTELLIGENCE REPORT",
        "=" * 52, "",
        f"Total requests: {kpis['total_requests']:,}",
        f"Open requests: {kpis['open_requests']:,}",
        f"Resolved requests: {kpis['resolved_requests']:,}",
        f"Resolution rate: {kpis['resolution_rate_pct']}%",
        f"Average resolution time: {kpis['avg_resolution_days'] if kpis['avg_resolution_days'] is not None else 'N/A'} days",
        f"High/critical open requests: {kpis['high_priority_open']:,}",
        f"Neighborhoods covered: {kpis['neighborhoods_covered']}", "",
        "KEY INSIGHTS", "-" * 20,
    ]
    lines.extend(f"- {item}" for item in build_insights(df))
    lines += ["", "OUTPUTS", "- neighborhood_summary.csv", "- priority_queue.csv",
              "- monthly_trends.png", "- neighborhood_backlog.png", "- open_issue_types.png", "",
              "Method note: risk_score is a transparent triage heuristic, not a validated predictive model."]
    path = out / "report.txt"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
