
"""Integration tests for the complete happiness EDA pipeline."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from happiness_analysis.analysis import analyze


SAMPLE_CSV = (
    Path(__file__).resolve().parents[1]
    / "fixtures"
    / "sample_happiness.csv"
)


def test_complete_pipeline():
    """Test the complete CSV-to-analysis pipeline."""

    result = analyze(SAMPLE_CSV)

    # 1. Check cleaning report
    assert result["cleaning_report"] == {
        "original_rows": 9,
        "removed_aggregates": 1,
        "removed_missing": 1,
        "cleaned_rows": 7,
        "number_of_countries": 4,
        "min_year": 2024,
        "max_year": 2025,
    }

    # 2. Check available years
    assert result["available_years"] == [
        2024,
        2025,
    ]

    # 3. Check available countries
    assert result["available_countries"] == [
        "Country A",
        "Country B",
        "Country C",
        "Kosovo",
    ]

    # 4. Check descriptive statistics
    summary = {
        row["year"]: row
        for row in result["summary_statistics"]
    }

    assert summary[2024]["count"] == 3
    assert summary[2024]["mean"] == pytest.approx(6.0)
    assert summary[2024]["std"] == pytest.approx(2.0)

    assert summary[2025]["count"] == 4
    assert summary[2025]["mean"] == pytest.approx(7.0)
    assert summary[2025]["median"] == pytest.approx(7.0)

    # 5. Check histogram frequencies
    for histogram in result["histogram"]:

        year = histogram["year"]

        total = sum(
            item["count"]
            for item in histogram["bins"]
        )

        assert total == summary[year]["count"]

    # 6. Check country rankings
    ranking = {
        row["year"]: row
        for row in result["country_ranking"]
    }

    assert ranking[2024]["top"][0] == {
        "country": "Country C",
        "happiness": 8.0,
    }

    assert ranking[2025]["bottom"][0] == {
        "country": "Country A",
        "happiness": 5.0,
    }

    # 7. Check country trend records
    assert len(result["country_trends"]) == 7

    # 8. Check boxplot results
    boxplots = {
        row["year"]: row
        for row in result["yearly_boxplot"]
    }

    assert boxplots[2024]["q1"] == pytest.approx(5.0)
    assert boxplots[2024]["median"] == pytest.approx(6.0)
    assert boxplots[2024]["q3"] == pytest.approx(7.0)

    # 9. Check JSON serialization
    serialized = json.dumps(
        result,
        allow_nan=False,
    )

    assert json.loads(serialized) == result


def test_cli_json_output(tmp_path):
    """Test CLI execution and JSON file creation."""

    output_file = tmp_path / "result.json"

    process = subprocess.run(
        [
            sys.executable,
            "-m",
            "happiness_analysis.cli",
            str(SAMPLE_CSV),
            "--output",
            str(output_file),
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )

    # Check successful CLI execution
    assert process.returncode == 0, process.stderr

    assert "Analysis completed successfully." in (
        process.stdout
    )

    # Check output file creation
    assert output_file.exists()

    # Read generated JSON
    with output_file.open(encoding="utf-8") as file:
        cli_result = json.load(file)

    # Compare CLI results with direct function call
    expected = analyze(SAMPLE_CSV)

    assert cli_result == expected


def test_cli_repeatability(tmp_path):
    """Test repeated CLI execution using the same CSV."""

    output1 = tmp_path / "run1.json"
    output2 = tmp_path / "run2.json"

    for output_file in [output1, output2]:

        process = subprocess.run(
            [
                sys.executable,
                "-m",
                "happiness_analysis.cli",
                str(SAMPLE_CSV),
                "--output",
                str(output_file),
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )

        assert process.returncode == 0, process.stderr

        assert output_file.exists()

    # Compare the complete output files
    assert output1.read_bytes() == output2.read_bytes()
