"""Small synthetic tests for the real A/B-test calculations."""

import pandas as pd
import pytest

from ab_test import (
    calculate_bounce_rates,
    compare_bounce_rates,
    filter_eligible_sessions,
    find_test_start_pageview_id,
    summarize_test_sessions,
)


def test_filter_sessions_excludes_cutoff_and_wrong_campaign():
    sessions = pd.DataFrame(
        {
            "website_session_id": [1, 2, 3, 4, 5],
            "created_at": [
                "2012-07-27 23:59:59",  # included
                "2012-07-28 00:00:00",  # cutoff is exclusive
                "2012-07-20 12:00:00",  # wrong source
                "2012-07-20 12:00:00",  # wrong campaign
                "2012-07-20 12:00:00",  # included
            ],
            "utm_source": ["gsearch", "gsearch", "bsearch", "gsearch", "gsearch"],
            "utm_campaign": ["nonbrand", "nonbrand", "nonbrand", "brand", "nonbrand"],
        }
    )

    result = filter_eligible_sessions(sessions)

    assert result["website_session_id"].tolist() == [1, 5]
    assert pd.api.types.is_datetime64_any_dtype(result["created_at"])
    assert len(sessions) == 5  # the input DataFrame was not modified


def test_first_lander_pageview_uses_earliest_id_not_row_order():
    pageviews = pd.DataFrame(
        {
            "website_pageview_id": [23508, 23504, 23503, 23506],
            "pageview_url": ["/lander-1", "/lander-1", "/home", "/lander-1"],
        }
    )

    assert find_test_start_pageview_id(pageviews) == 23504


def test_first_lander_pageview_missing_raises_error():
    pageviews = pd.DataFrame({"website_pageview_id": [1], "pageview_url": ["/home"]})

    with pytest.raises(ValueError, match="No pageviews found"):
        find_test_start_pageview_id(pageviews)


def test_session_summary_counts_bounces_and_avoids_partial_old_sessions():
    eligible = pd.DataFrame({"website_session_id": [1, 2, 3, 4]})
    # Intentionally unordered: session 1 starts *before* the A/B test but
    # visits another page after it. It must not be counted in the experiment.
    pageviews = pd.DataFrame(
        {
            "website_session_id": [2, 1, 3, 2, 1, 4],
            "website_pageview_id": [23506, 23503, 23507, 23505, 23510, 23508],
            "pageview_url": [
                "/products",
                "/home",
                "/lander-1",
                "/home",
                "/cart",
                "/lander-1",
            ],
        }
    )

    result = summarize_test_sessions(pageviews, eligible, 23504)
    by_id = result.set_index("website_session_id")

    assert set(by_id.index) == {2, 3, 4}
    assert by_id.loc[2, "landing_page"] == "/home"
    assert by_id.loc[2, "total_pageviews"] == 2
    assert by_id.loc[2, "bounced"] == 0
    assert by_id.loc[3, "bounced"] == 1
    assert by_id.loc[4, "bounced"] == 1
    assert result["website_session_id"].is_unique


def test_bounce_rates_count_sessions_and_bounces():
    summary = pd.DataFrame(
        {
            "website_session_id": [11, 12, 13, 14],
            "landing_page": ["/home", "/home", "/lander-1", "/lander-1"],
            "bounced": [1, 0, 0, 0],
        }
    )

    rates = calculate_bounce_rates(summary).set_index("landing_page")

    assert rates.loc["/home", "sessions"] == 2
    assert rates.loc["/home", "bounced_sessions"] == 1
    assert rates.loc["/home", "bounce_rate"] == pytest.approx(0.5)
    assert rates.loc["/lander-1", "bounce_rate"] == pytest.approx(0.0)
    assert rates.loc["/home", "1-p"] == pytest.approx(0.5)


def test_bounce_rates_reject_empty_input():
    with pytest.raises(ValueError, match="No A/B-test sessions"):
        calculate_bounce_rates(pd.DataFrame())


@pytest.mark.parametrize(
    ("home_rate", "lander_rate", "expected_difference"),
    [(0.60, 0.50, 0.10), (0.45, 0.45, 0.0), (0.50, 0.60, -0.10)],
)
def test_point_estimate_has_correct_direction(
    home_rate, lander_rate, expected_difference
):
    rates = pd.DataFrame(
        {
            "landing_page": ["/home", "/lander-1"],
            "sessions": [100, 100],
            "bounce_rate": [home_rate, lander_rate],
        }
    )

    result = compare_bounce_rates(rates)

    assert result["point_estimate"] == pytest.approx(expected_difference)
    assert result["z_critical"] == pytest.approx(1.959963984540054)


def test_confidence_interval_matches_expected_formula():
    rates = pd.DataFrame(
        {
            "landing_page": ["/home", "/lander-1"],
            "sessions": [100, 100],
            "bounce_rate": [0.6, 0.5],
        }
    )
    result = compare_bounce_rates(rates)

    expected_se = (0.6 * 0.4 / 100 + 0.5 * 0.5 / 100) ** 0.5
    expected_margin = 1.959963984540054 * expected_se
    assert result["standard_error"] == pytest.approx(expected_se)
    assert result["margin_of_error"] == pytest.approx(expected_margin)
    assert result["lower_limit"] == pytest.approx(0.1 - expected_margin)
    assert result["upper_limit"] == pytest.approx(0.1 + expected_margin)
    assert result["statistically_significant"] is False


def test_large_sample_detects_significant_bounce_reduction():
    rates = pd.DataFrame(
        {
            "landing_page": ["/home", "/lander-1"],
            "sessions": [2000, 2000],
            "bounce_rate": [0.60, 0.50],
        }
    )
    result = compare_bounce_rates(rates)

    assert result["lower_limit"] > 0
    assert result["statistically_significant"] is True


def test_missing_comparison_page_raises_clear_error():
    rates = pd.DataFrame(
        {"landing_page": ["/home"], "sessions": [10], "bounce_rate": [0.6]}
    )

    with pytest.raises(ValueError, match="/lander-1"):
        compare_bounce_rates(rates)


@pytest.mark.parametrize("confidence_level", [0, 1, -0.2, 1.2])
def test_invalid_confidence_level_raises_error(confidence_level):
    with pytest.raises(ValueError, match="confidence_level"):
        compare_bounce_rates(pd.DataFrame(), confidence_level)
