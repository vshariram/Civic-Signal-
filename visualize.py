"""Create reproducible Matplotlib charts for CivicSignal."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from .analysis import neighborhood_summary, monthly_trends

def create_charts(df: pd.DataFrame, output_dir: str | Path) -> list[Path]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = []

    trends = monthly_trends(df)
    fig, ax = plt.subplots(figsize=(10, 5))
    if not trends.empty:
        ax.plot(trends["month"], trends["requests"], marker="o", linewidth=2, label="Requests")
        ax.plot(trends["month"], trends["resolved"], marker="s", linewidth=2, label="Resolved")
        ax.tick_params(axis="x", rotation=45)
        ax.legend()
    ax.set_title("Monthly Civic Service Activity")
    ax.set_ylabel("Number of requests")
    ax.set_xlabel("Month")
    ax.grid(alpha=.25)
    fig.tight_layout()
    p = out / "monthly_trends.png"; fig.savefig(p, dpi=160); plt.close(fig); paths.append(p)

    area = neighborhood_summary(df).sort_values("open_requests")
    fig, ax = plt.subplots(figsize=(9, 5))
    if not area.empty:
        ax.barh(area["neighborhood"], area["open_requests"])
    ax.set_title("Open Requests by Neighborhood")
    ax.set_xlabel("Open requests")
    ax.grid(axis="x", alpha=.25)
    fig.tight_layout()
    p = out / "neighborhood_backlog.png"; fig.savefig(p, dpi=160); plt.close(fig); paths.append(p)

    counts = df.loc[df["is_open"], "issue_type"].value_counts().sort_values()
    fig, ax = plt.subplots(figsize=(9, 5))
    if not counts.empty:
        ax.barh(counts.index.astype(str), counts.values)
    ax.set_title("Open Requests by Issue Type")
    ax.set_xlabel("Open requests")
    ax.grid(axis="x", alpha=.25)
    fig.tight_layout()
    p = out / "open_issue_types.png"; fig.savefig(p, dpi=160); plt.close(fig); paths.append(p)
    return paths
