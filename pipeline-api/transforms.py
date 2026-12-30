"""Pure, independently testable transformations for the landing-page experiment."""

import math

import pandas as pd

LANDING_PAGES = ("/home", "/lander-1")
END_DATE = pd.Timestamp("2012-07-28")


def check_table(df: pd.DataFrame, required: set[str], name: str, key: str) -> None:
    """Fail fast for broken input schemas or duplicate primary keys."""
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"{name}: missing columns {sorted(missing)}")
    if df.empty:
        raise ValueError(f"{name}: input is empty")
    if df[key].isna().any() or df[key].duplicated().any():
        raise ValueError(f"{name}: {key} must be unique and non-null")


def validate_sources(
    sessions: pd.DataFrame, pageviews: pd.DataFrame, orders: pd.DataFrame
) -> None:
    """Validate source schemas and primary keys before any transformations."""
    check_table(
        sessions,
        {"website_session_id", "created_at", "utm_source", "utm_campaign"},
        "website_sessions",
        "website_session_id",
    )
    check_table(
        pageviews,
        {"website_pageview_id", "website_session_id", "created_at", "pageview_url"},
        "website_pageviews",
        "website_pageview_id",
    )
    check_table(orders, {"order_id", "website_session_id"}, "orders", "order_id")


def build_session_facts(
    sessions: pd.DataFrame, pageviews: pd.DataFrame, orders: pd.DataFrame
) -> pd.DataFrame:
    """Build one row per eligible A/B-test session."""
    validate_sources(sessions, pageviews, orders)

    sessions = sessions.copy()
    pageviews = pageviews.copy()
    sessions["created_at"] = pd.to_datetime(sessions["created_at"], errors="raise")
    pageviews["created_at"] = pd.to_datetime(pageviews["created_at"], errors="raise")

    first_lander = pageviews.loc[pageviews["pageview_url"].eq("/lander-1")].sort_values(
        ["created_at", "website_pageview_id"]
    )
    if first_lander.empty:
        raise ValueError("No /lander-1 pageview found; experiment start unknown")
    first_session_id = first_lander.iloc[0]["website_session_id"]
    first_session = sessions.loc[
        sessions["website_session_id"].eq(first_session_id), "created_at"
    ]
    if first_session.empty:
        raise ValueError("First /lander-1 pageview has no matching session")
    test_start = first_session.iloc[0]
    if test_start >= END_DATE:
        raise ValueError("Experiment start is on or after the experiment end date")

    eligible = sessions.loc[
        sessions["created_at"].ge(test_start)
        & sessions["created_at"].lt(END_DATE)
        & sessions["utm_source"].eq("gsearch")
        & sessions["utm_campaign"].eq("nonbrand")
    ].copy()
    if eligible.empty:
        raise ValueError("No sessions meet the experiment filters")

    filtered_views = pageviews.loc[
        pageviews["website_session_id"].isin(eligible["website_session_id"])
    ]
    landing = (
        filtered_views.sort_values(
            ["website_session_id", "created_at", "website_pageview_id"]
        )
        .groupby("website_session_id", as_index=False)
        .agg(
            landing_page=("pageview_url", "first"),
            pageviews=("website_pageview_id", "size"),
        )
    )
    facts = eligible[["website_session_id", "created_at"]].merge(
        landing, on="website_session_id", how="inner", validate="one_to_one"
    )
    facts = facts.loc[facts["landing_page"].isin(LANDING_PAGES)].copy()
    if facts.empty:
        raise ValueError("No eligible /home or /lander-1 landing sessions")

    converted_sessions = (
        orders[["website_session_id"]].drop_duplicates().assign(converted=1)
    )
    facts = facts.merge(
        converted_sessions, on="website_session_id", how="left", validate="one_to_one"
    )
    facts["converted"] = facts["converted"].fillna(0).astype(int)
    facts["bounced"] = facts["pageviews"].eq(1).astype(int)
    return facts.sort_values("website_session_id").reset_index(drop=True)


def build_summary(facts: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Create landing-page metrics plus the normal-approximation 95% CI."""
    summary = facts.groupby("landing_page", as_index=False).agg(
        sessions=("website_session_id", "size"),
        bounced_sessions=("bounced", "sum"),
        converted_sessions=("converted", "sum"),
    )
    if set(summary["landing_page"]) != set(LANDING_PAGES):
        raise ValueError("Both /home and /lander-1 must be represented")

    summary["bounce_rate"] = summary["bounced_sessions"] / summary["sessions"]
    summary["conversion_rate"] = summary["converted_sessions"] / summary["sessions"]
    by_page = summary.set_index("landing_page")
    home_rate = float(by_page.loc["/home", "bounce_rate"])
    lander_rate = float(by_page.loc["/lander-1", "bounce_rate"])
    n_home = int(by_page.loc["/home", "sessions"])
    n_lander = int(by_page.loc["/lander-1", "sessions"])
    diff = home_rate - lander_rate
    standard_error = math.sqrt(
        home_rate * (1 - home_rate) / n_home
        + lander_rate * (1 - lander_rate) / n_lander
    )
    effects = pd.DataFrame(
        [
            {
                "bounce_rate_reduction_pp": diff * 100,
                "relative_bounce_reduction_pct": (diff / home_rate * 100)
                if home_rate
                else float("nan"),
                "ci95_lower_pp": (diff - 1.96 * standard_error) * 100,
                "ci95_upper_pp": (diff + 1.96 * standard_error) * 100,
            }
        ]
    )
    return summary.sort_values("landing_page").reset_index(drop=True), effects
