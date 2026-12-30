"""Reusable calculations extracted from the landing-page A/B-test notebook.

The functions accept DataFrames rather than reading CSV files themselves,
which lets pytest exercise them using tiny, predictable sample datasets.
"""

import numpy as np
import pandas as pd
from scipy.stats import norm

CONTROL_PAGE = "/home"
VARIANT_PAGE = "/lander-1"


def filter_eligible_sessions(
    sessions: pd.DataFrame,
    cutoff: str = "2012-07-28",
    source: str = "gsearch",
    campaign: str = "nonbrand",
) -> pd.DataFrame:
    """Select eligible sessions strictly before the cutoff date."""
    created_at = pd.to_datetime(sessions["created_at"])
    matches = (
        (created_at < pd.Timestamp(cutoff))
        & (sessions["utm_source"] == source)
        & (sessions["utm_campaign"] == campaign)
    )
    eligible = sessions.loc[matches].copy()
    eligible["created_at"] = created_at.loc[matches]
    return eligible


def find_test_start_pageview_id(
    pageviews: pd.DataFrame,
    landing_page: str = VARIANT_PAGE,
) -> int:
    """Find the first pageview ID for the new landing page."""
    ids = pageviews.loc[
        pageviews["pageview_url"] == landing_page, "website_pageview_id"
    ]
    if ids.empty:
        raise ValueError(f"No pageviews found for {landing_page!r}")
    return int(ids.min())


def summarize_test_sessions(
    pageviews: pd.DataFrame,
    eligible_sessions: pd.DataFrame,
    test_start_pageview_id: int,
) -> pd.DataFrame:
    """Return one row per eligible session, including bounce indicator.

    The pageview cutoff is applied to each session's *first* pageview ID.
    Applying it directly to individual pageviews could truncate an old
    session and incorrectly label a later pageview as its landing page.
    """
    eligible_ids = eligible_sessions[["website_session_id"]]
    relevant_pageviews = pageviews.merge(
        eligible_ids,
        on="website_session_id",
        how="inner",
        validate="many_to_one",
    )
    summary = (
        relevant_pageviews.sort_values(["website_session_id", "website_pageview_id"])
        .groupby("website_session_id")
        .agg(
            first_pageview_id=("website_pageview_id", "first"),
            landing_page=("pageview_url", "first"),
            total_pageviews=("website_pageview_id", "count"),
        )
        .reset_index()
    )
    in_test = (summary["first_pageview_id"] >= test_start_pageview_id) & summary[
        "landing_page"
    ].isin([CONTROL_PAGE, VARIANT_PAGE])
    result = summary.loc[in_test].copy()
    result["bounced"] = (result["total_pageviews"] == 1).astype(int)
    return result


def calculate_bounce_rates(session_summary: pd.DataFrame) -> pd.DataFrame:
    """Calculate sessions, bounced sessions and bounce rate per landing page."""
    if session_summary.empty:
        raise ValueError("No A/B-test sessions to summarize")
    rates = (
        session_summary.groupby("landing_page")
        .agg(
            sessions=("website_session_id", "nunique"),
            bounced_sessions=("bounced", "sum"),
            bounce_rate=("bounced", "mean"),
        )
        .reset_index()
    )
    rates["1-p"] = 1 - rates["bounce_rate"]
    return rates


def compare_bounce_rates(
    rates: pd.DataFrame,
    confidence_level: float = 0.95,
) -> dict[str, float | bool]:
    """Compute the unpooled Wald CI for control-minus-variant bounce rates.

    This reproduces the two-independent-proportions formula in the notebook.
    Interpretation assumes that the experiment meets its statistical design
    assumptions (e.g. properly assigned independent sessions).
    """
    if not 0 < confidence_level < 1:
        raise ValueError("confidence_level must be strictly between 0 and 1")

    def extract(page: str) -> tuple[float, int]:
        matching = rates.loc[rates["landing_page"] == page]
        if len(matching) != 1:
            raise ValueError(f"Expected exactly one row for {page!r}")
        record = matching.iloc[0]
        rate = float(record["bounce_rate"])
        size = int(record["sessions"])
        if not 0 <= rate <= 1 or size <= 0:
            raise ValueError("Bounce rates must be in [0, 1] and counts positive")
        return rate, size

    p_home, n_home = extract(CONTROL_PAGE)
    p_lander, n_lander = extract(VARIANT_PAGE)

    difference = p_home - p_lander
    standard_error = float(
        np.sqrt(p_home * (1 - p_home) / n_home + p_lander * (1 - p_lander) / n_lander)
    )
    z_critical = float(norm.ppf(1 - (1 - confidence_level) / 2))
    margin_of_error = z_critical * standard_error
    lower_limit = difference - margin_of_error
    upper_limit = difference + margin_of_error

    return {
        "point_estimate": difference,
        "z_critical": z_critical,
        "standard_error": standard_error,
        "margin_of_error": margin_of_error,
        "lower_limit": lower_limit,
        "upper_limit": upper_limit,
        "statistically_significant": lower_limit > 0 or upper_limit < 0,
    }
