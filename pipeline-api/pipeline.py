"""Run with `python pipeline.py` or schedule with `python pipeline.py --serve`."""

import sys
from pathlib import Path

import pandas as pd
from prefect import flow, get_run_logger, task

from transforms import build_session_facts, build_summary, validate_sources

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
OUTPUT_DIR = ROOT / "data" / "processed"


@task(name="Extract CSVs", retries=1, retry_delay_seconds=3)
def extract() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Read the original CSV datasets, leaving source data unchanged."""
    sessions = pd.read_csv(RAW_DIR / "website_sessions.csv", parse_dates=["created_at"])
    pageviews = pd.read_csv(
        RAW_DIR / "website_pageviews.csv", parse_dates=["created_at"]
    )
    orders = pd.read_csv(RAW_DIR / "orders.csv")
    return sessions, pageviews, orders


@task(name="Validate input schemas")
def validate(
    sessions: pd.DataFrame, pageviews: pd.DataFrame, orders: pd.DataFrame
) -> None:
    validate_sources(sessions, pageviews, orders)


@task(name="Transform session-level data")
def transform(
    sessions: pd.DataFrame, pageviews: pd.DataFrame, orders: pd.DataFrame
) -> pd.DataFrame:
    return build_session_facts(sessions, pageviews, orders)


@task(name="Aggregate A/B metrics")
def aggregate(facts: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    return build_summary(facts)


@task(name="Export processed CSVs")
def export(facts: pd.DataFrame, summary: pd.DataFrame, effects: pd.DataFrame) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    files = {
        "ab_session_facts.csv": facts,
        "ab_landing_page_summary.csv": summary,
        "ab_effect_estimate.csv": effects,
    }
    logger = get_run_logger()
    for filename, table in files.items():
        table.to_csv(OUTPUT_DIR / filename, index=False)
        logger.info("Exported %s with %s rows", filename, len(table))


@flow(name="Maven landing-page AB ETL")
def ab_pipeline() -> None:
    sessions, pageviews, orders = extract()
    validate(sessions, pageviews, orders)
    facts = transform(sessions, pageviews, orders)
    summary, effects = aggregate(facts)
    export(facts, summary, effects)


if __name__ == "__main__":
    if "--serve" in sys.argv:
        # A served deployment needs a running Prefect API and this process online.
        ab_pipeline.serve(name="daily-ab-report", cron="0 9 * * *")
    else:
        ab_pipeline()
