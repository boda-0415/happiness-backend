
"""Unit tests for World Happiness analysis functions."""

from io import StringIO

import pandas as pd
import pytest

from happiness_analysis.analysis import (
    load_data,
    validate_data,
    clean_data,
    summary_statistics,
    happiness_distribution,
    country_ranking,
    happiness_trends,
    yearly_boxplot,
)


@pytest.fixture
def sample_data():
    """Create a small dataset with known statistical results."""

    return pd.DataFrame({
        "country": [
            "Country A",
            "Country B",
            "Country C",
            "Country A",
            "Country B",
            "Country C",
        ],
        "code": [
            "AAA", "BBB", "CCC",
            "AAA", "BBB", "CCC",
        ],
        "year": [
            2024, 2024, 2024,
            2025, 2025, 2025,
        ],
        "happiness": [
            4.0, 6.0, 8.0,
            5.0, 7.0, 9.0,
        ],
    })


def test_load_data():
    """Test CSV loading."""

    csv = StringIO(
        "Entity,Code,Year,Self-reported life satisfaction\n"
        "Country A,AAA,2025,6.0\n"
    )

    df = load_data(csv)

    assert df.shape == (1, 4)
    assert df.loc[0, "Entity"] == "Country A"


def test_validate_data():
    """Test column renaming and data types."""

    raw = pd.DataFrame({
        "Entity": ["Country A"],
        "Code": ["AAA"],
        "Year": ["2025"],
        "Self-reported life satisfaction": ["6.0"],
    })

    result = validate_data(raw)

    assert result.columns.tolist() == [
        "country", "code", "year", "happiness"
    ]

    assert result.loc[0, "year"] == 2025
    assert result.loc[0, "happiness"] == 6.0

    assert pd.api.types.is_integer_dtype(result["year"])
    assert pd.api.types.is_float_dtype(result["happiness"])


def test_clean_data(sample_data):
    """Test aggregate and missing-value removal."""

    extra = pd.DataFrame({
        "country": ["World", "Country D", "Kosovo"],
        "code": ["OWID_WRL", "DDD", "OWID_KOS"],
        "year": [2025, 2025, 2025],
        "happiness": [6.0, float("nan"), 7.0],
    })

    df = pd.concat(
        [sample_data, extra],
        ignore_index=True,
    )

    cleaned, report = clean_data(df)

    assert report["original_rows"] == 9
    assert report["removed_aggregates"] == 1
    assert report["removed_missing"] == 1
    assert report["cleaned_rows"] == 7
    assert report["number_of_countries"] == 4

    assert "OWID_WRL" not in cleaned["code"].values
    assert "OWID_KOS" in cleaned["code"].values
    assert cleaned["happiness"].notna().all()

    expected = cleaned.sort_values(
        ["country", "year"]
    ).reset_index(drop=True)

    pd.testing.assert_frame_equal(cleaned, expected)


def test_summary_statistics(sample_data):
    """Test descriptive statistics against known values."""

    result = summary_statistics(sample_data)

    assert len(result) == 2

    stats = result[0]

    assert stats["year"] == 2024
    assert stats["count"] == 3

    assert stats["mean"] == pytest.approx(6.0)
    assert stats["std"] == pytest.approx(2.0)
    assert stats["min"] == 4.0
    assert stats["q1"] == pytest.approx(5.0)
    assert stats["median"] == pytest.approx(6.0)
    assert stats["q3"] == pytest.approx(7.0)
    assert stats["max"] == 8.0


def test_summary_single_observation():
    """Test undefined standard deviation for one observation."""

    df = pd.DataFrame({
        "year": [2025],
        "happiness": [6.0],
    })

    stats = summary_statistics(df)[0]

    assert stats["count"] == 1
    assert stats["mean"] == 6.0
    assert stats["std"] is None


def test_happiness_distribution(sample_data):
    """Test histogram frequencies."""

    result = happiness_distribution(sample_data)

    histogram = result[0]

    assert histogram["year"] == 2024

    counts = [
        item["count"]
        for item in histogram["bins"]
    ]

    assert counts == [
        0, 0, 0, 0, 1,
        0, 1, 0, 1, 0,
    ]

    assert sum(counts) == 3


def test_histogram_boundaries():
    """Test histogram interval boundaries."""

    df = pd.DataFrame({
        "year": [2025] * 5,
        "happiness": [0.0, 0.999, 1.0, 9.0, 10.0],
    })

    result = happiness_distribution(df)[0]

    counts = [
        item["count"]
        for item in result["bins"]
    ]

    assert counts == [
        2, 1, 0, 0, 0,
        0, 0, 0, 0, 2,
    ]


def test_country_ranking(sample_data):
    """Test top and bottom country rankings."""

    result = country_ranking(
        sample_data,
        top_n=2,
    )

    ranking = result[0]

    assert ranking["year"] == 2024

    assert ranking["top"] == [
        {"country": "Country C", "happiness": 8.0},
        {"country": "Country B", "happiness": 6.0},
    ]

    assert ranking["bottom"] == [
        {"country": "Country A", "happiness": 4.0},
        {"country": "Country B", "happiness": 6.0},
    ]


def test_ranking_tie():
    """Test deterministic ordering for equal scores."""

    df = pd.DataFrame({
        "country": ["Country B", "Country A"],
        "year": [2025, 2025],
        "happiness": [7.0, 7.0],
    })

    result = country_ranking(df)[0]

    assert result["top"][0]["country"] == "Country A"
    assert result["bottom"][0]["country"] == "Country A"


def test_happiness_trends(sample_data):
    """Test country trend ordering."""

    result = happiness_trends(sample_data)

    assert len(result) == 6

    assert result[0] == {
        "country": "Country A",
        "year": 2024,
        "happiness": 4.0,
    }

    assert result[1] == {
        "country": "Country A",
        "year": 2025,
        "happiness": 5.0,
    }

    expected = sorted(
        result,
        key=lambda row: (row["country"], row["year"]),
    )

    assert result == expected


def test_yearly_boxplot(sample_data):
    """Test boxplot statistics."""

    result = yearly_boxplot(sample_data)

    box = result[0]

    assert box["year"] == 2024
    assert box["q1"] == pytest.approx(5.0)
    assert box["median"] == pytest.approx(6.0)
    assert box["q3"] == pytest.approx(7.0)
    assert box["iqr"] == pytest.approx(2.0)

    assert box["lower_whisker"] == 4.0
    assert box["upper_whisker"] == 8.0

    assert box["outliers"] == []


def test_boxplot_outliers():
    """Test Tukey outlier detection."""

    df = pd.DataFrame({
        "year": [2025] * 5,
        "happiness": [1.0, 5.0, 5.0, 6.0, 7.0],
    })

    box = yearly_boxplot(df)[0]

    assert box["q1"] == pytest.approx(5.0)
    assert box["q3"] == pytest.approx(6.0)
    assert box["iqr"] == pytest.approx(1.0)

    assert box["lower_whisker"] == 5.0
    assert box["upper_whisker"] == 7.0

    assert box["outliers"] == [1.0]
