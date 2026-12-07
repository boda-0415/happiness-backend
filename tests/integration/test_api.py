
"""Integration tests for the World Happiness FastAPI backend."""

import json
from pathlib import Path

import pytest
from click.testing import CliRunner
from fastapi.testclient import TestClient

from happiness_analysis.api import app
from happiness_analysis.analysis import analyze
from happiness_analysis.cli import main


SAMPLE_CSV = (
    Path(__file__).resolve().parents[1]
    / "fixtures"
    / "sample_happiness.csv"
)

HEADER = (
    "Entity,Code,Year,"
    "Self-reported life satisfaction\n"
)


@pytest.fixture
def client():
    """Create a FastAPI test client."""

    with TestClient(app) as test_client:
        yield test_client


def test_health(client):
    """Test the backend health check."""

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_predict_valid_csv(client):
    """Test a valid CSV upload."""

    with SAMPLE_CSV.open("rb") as file:

        response = client.post(
            "/predict",
            files={
                "file": (
                    SAMPLE_CSV.name,
                    file,
                    "text/csv",
                )
            },
        )

    assert response.status_code == 200

    result = response.json()

    # Check the complete analysis result
    assert result == analyze(SAMPLE_CSV)

    # Check cleaning report
    assert result["cleaning_report"] == {
        "original_rows": 9,
        "removed_aggregates": 1,
        "removed_missing": 1,
        "cleaned_rows": 7,
        "number_of_countries": 4,
        "min_year": 2024,
        "max_year": 2025,
    }

    # Check descriptive statistics
    summary = {
        row["year"]: row
        for row in result["summary_statistics"]
    }

    assert summary[2024]["mean"] == pytest.approx(6.0)
    assert summary[2025]["mean"] == pytest.approx(7.0)

    assert len(result["country_trends"]) == 7


def test_api_cli_consistency(client):
    """Check that API and CLI produce identical results."""

    # Execute the CLI
    runner = CliRunner()

    cli_response = runner.invoke(
        main,
        [str(SAMPLE_CSV)],
    )

    assert cli_response.exit_code == 0

    cli_result = json.loads(cli_response.output)

    # Execute the API
    with SAMPLE_CSV.open("rb") as file:

        api_response = client.post(
            "/predict",
            files={
                "file": (
                    SAMPLE_CSV.name,
                    file,
                    "text/csv",
                )
            },
        )

    assert api_response.status_code == 200

    api_result = api_response.json()

    # Compare complete JSON objects
    assert cli_result == api_result


@pytest.mark.parametrize(
    "csv_text, expected_error",
    [
        pytest.param(
            HEADER + "Country A,AAA,2025,12.0\n",
            "Happiness score must be between 0 and 10",
            id="invalid-happiness",
        ),
        pytest.param(
            "Entity,Code,Year\nCountry A,AAA,2025\n",
            "Missing required columns",
            id="missing-column",
        ),
        pytest.param(
            "",
            "CSV file is empty",
            id="empty-csv",
        ),
    ],
)
def test_predict_invalid_csv(
    client,
    csv_text,
    expected_error,
):
    """Reject invalid CSV uploads with HTTP 422."""

    response = client.post(
        "/predict",
        files={
            "file": (
                "invalid.csv",
                csv_text.encode("utf-8"),
                "text/csv",
            )
        },
    )

    assert response.status_code == 422

    assert expected_error in response.json()["detail"]


def test_predict_missing_file(client):
    """Reject requests without an uploaded file."""

    response = client.post("/predict")

    assert response.status_code == 422
    assert "detail" in response.json()
