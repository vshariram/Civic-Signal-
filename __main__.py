"""Command-line entry point: python -m civicsignal."""
import argparse
from pathlib import Path
from .analysis import load_requests, calculate_kpis, build_insights, priority_queue
from .report import generate_report

def main():
    parser = argparse.ArgumentParser(description="Analyze city service requests with CivicSignal.")
    parser.add_argument("--input", default="data/sample_requests.csv", help="Path to input CSV")
    parser.add_argument("--output", default="outputs", help="Directory for reports and charts")
    args = parser.parse_args()
    df = load_requests(args.input)
    print("\nCIVICSIGNAL | CITY SERVICE INTELLIGENCE\n")
    for key, value in calculate_kpis(df).items():
        print(f"{key.replace('_', ' ').title():28} {value}")
    print("\nKEY INSIGHTS")
    for insight in build_insights(df):
        print(f" • {insight}")
    print("\nTOP PRIORITY QUEUE")
    queue = priority_queue(df, 10)
    print(queue.to_string(index=False) if not queue.empty else "No open requests.")
    report = generate_report(df, args.output)
    print(f"\nReport and charts saved to: {Path(args.output).resolve()}")
    print(f"Report: {report.name}")

if __name__ == "__main__":
    main()
