"""Unit tests that run without Prefect or the full Maven datasets."""

import pandas as pd
import pytest

from transforms import build_session_facts, build_summary


def sample_data():
    sessions = pd.DataFrame(
        [
            (1, "2012-06-18 10:00", "gsearch", "nonbrand"),  # pre-test
            (2, "2012-06-19 12:00", "gsearch", "nonbrand"),
            (3, "2012-06-19 12:01", "gsearch", "nonbrand"),
            (4, "2012-06-19 12:02", "gsearch", "nonbrand"),
            (5, "2012-07-29 10:00", "gsearch", "nonbrand"),  # post-test
            (6, "2012-06-19 12:03", "bsearch", "nonbrand"),  # wrong source
        ],
        columns=["website_session_id", "created_at", "utm_source", "utm_campaign"],
    )
    pageviews = pd.DataFrame(
        [
            (1, 1, "2012-06-18 10:00:01", "/home"),
            (2, 2, "2012-06-19 12:00:01", "/lander-1"),
            (3, 2, "2012-06-19 12:00:03", "/products"),
            (4, 3, "2012-06-19 12:01:01", "/home"),
            (5, 4, "2012-06-19 12:02:01", "/lander-1"),
            (6, 5, "2012-07-29 10:00:01", "/home"),
            (7, 6, "2012-06-19 12:03:01", "/home"),
        ],
        columns=[
            "website_pageview_id",
            "website_session_id",
            "created_at",
            "pageview_url",
        ],
    )
    orders = pd.DataFrame([(9, 2)], columns=["order_id", "website_session_id"])
    return sessions, pageviews, orders


def test_filters_landings_and_bounces():
    facts = build_session_facts(*sample_data())
    assert set(facts["website_session_id"]) == {2, 3, 4}
    by_id = facts.set_index("website_session_id")
    assert by_id.loc[2, "bounced"] == 0
    assert by_id.loc[3, "bounced"] == 1
    assert by_id.loc[4, "bounced"] == 1
    assert by_id.loc[2, "converted"] == 1


def test_summary_and_95pct_ci():
    facts = build_session_facts(*sample_data())
    summary, effects = build_summary(facts)
    by_page = summary.set_index("landing_page")
    assert by_page.loc["/home", "bounce_rate"] == 1.0
    assert by_page.loc["/lander-1", "bounce_rate"] == 0.5
    assert effects.loc[0, "bounce_rate_reduction_pp"] == pytest.approx(50.0)
    assert effects.loc[0, "ci95_lower_pp"] < 50 < effects.loc[0, "ci95_upper_pp"]


def test_missing_required_column_is_rejected():
    sessions, pageviews, orders = sample_data()
    sessions = sessions.drop(columns="utm_campaign")
    with pytest.raises(ValueError, match="missing columns"):
        build_session_facts(sessions, pageviews, orders)


def test_duplicate_session_id_is_rejected():
    sessions, pageviews, orders = sample_data()
    sessions = pd.concat([sessions, sessions.iloc[[0]]], ignore_index=True)
    with pytest.raises(ValueError, match="unique and non-null"):
        build_session_facts(sessions, pageviews, orders)


def test_transform_is_deterministic():
    from pandas.testing import assert_frame_equal

    datasets = sample_data()
    before = [frame.copy(deep=True) for frame in datasets]
    first = build_session_facts(*datasets)
    second = build_session_facts(*datasets)
    assert_frame_equal(first, second)
    for original, source in zip(before, datasets, strict=False):
        assert_frame_equal(original, source)
