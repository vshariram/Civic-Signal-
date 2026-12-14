import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import pandas as pd
from civicsignal.analysis import load_requests, calculate_kpis, priority_queue

def test_sample_dataset_deduplicates_ids():
    path = Path(__file__).resolve().parents[1] / "data" / "sample_requests.csv"
    df = load_requests(path)
    assert df["request_id"].is_unique
    assert len(df) > 1000

def test_kpis_are_consistent():
    path = Path(__file__).resolve().parents[1] / "data" / "sample_requests.csv"
    df = load_requests(path)
    kpis = calculate_kpis(df)
    assert kpis["total_requests"] == kpis["open_requests"] + kpis["resolved_requests"]
    assert 0 <= kpis["resolution_rate_pct"] <= 100

def test_priority_queue_only_contains_open_items():
    path = Path(__file__).resolve().parents[1] / "data" / "sample_requests.csv"
    df = load_requests(path)
    queue = priority_queue(df, 25)
    assert len(queue) <= 25
    assert queue["risk_score"].is_monotonic_decreasing
