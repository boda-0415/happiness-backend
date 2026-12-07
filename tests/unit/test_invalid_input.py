
"""Tests for invalid World Happiness input data."""

from io import StringIO

import pytest
from click.testing import CliRunner

from happiness_analysis.analysis import analyze
from happiness_analysis.cli import main


HEADER = (
    "Entity,Code,Year,"
    "Self-reported life satisfaction\n"
)

VALID_ROW = "Country A,AAA,2025,6.0\n"


@pytest.mark.parametrize(
    "csv_text, expected_error",
    [
        pytest.param(
            "Entity,Code,Year\nCountry A,AAA,2025\n",
            "Missing required columns",
            id="missing-column",
        ),
        pytest.param(
            HEADER,
            "Dataset contains no rows",
            id="no-data-rows",
        ),
        pytest.param(
            "",
            "CSV file is empty",
            id="empty-csv",
        ),
        pytest.param(
            HEADER + '"Country A,AAA,2025,6.0\n',
            "Invalid CSV format",
            id="malformed-csv",
        ),
        pytest.param(
            HEADER + ",AAA,2025,6.0\n",
            "country contains missing values",
            id="missing-country",
        ),
        pytest.param(
            HEADER + "Country A,,2025,6.0\n",
            "code contains missing values",
            id="missing-code",
        ),
        pytest.param(
            HEADER + "Country A,AAA,2025.5,6.0\n",
            "Year must be a four-digit integer",
            id="invalid-year",
        ),
        pytest.param(
            HEADER + "Country A,AAA,0000,6.0\n",
            "Year must be positive",
            id="zero-year",
        ),
        pytest.param(
            HEADER + "Country A,AAA,2025,abc\n",
            "Happiness score must be numeric",
            id="non-numeric-happiness",
        ),
        pytest.param(
            HEADER + "Country A,AAA,2025,-1.0\n",
            "Happiness score must be between 0 and 10",
            id="negative-happiness",
        ),
        pytest.param(
            HEADER + "Country A,AAA,2025,12.0\n",
            "Happiness score must be between 0 and 10",
            id="happiness-above-ten",
        ),
        pytest.param(
            HEADER + VALID_ROW + VALID_ROW,
            "Duplicate country-year observations",
            id="duplicate-observation",
        ),
        pytest.param(
            HEADER + "Country A,AAA,2025,\n",
            "No valid observations remain after cleaning",
            id="all-missing-happiness",
        ),
        pytest.param(
            HEADER + "World,OWID_WRL,2025,6.0\n",
            "No valid observations remain after cleaning",
            id="only-aggregate-data",
        ),
    ],
)
def test_invalid_csv(csv_text, expected_error):
    """Reject invalid CSV data with a clear error message."""

    with pytest.raises(
        ValueError,
        match=expected_error,
    ):
        analyze(StringIO(csv_text))


def test_cli_invalid_csv(tmp_path):
    """Reject invalid CSV input through the CLI."""

    input_file = tmp_path / "invalid.csv"
    output_file = tmp_path / "result.json"

    input_file.write_text(
        HEADER + "Country A,AAA,2025,12.0\n",
        encoding="utf-8",
    )

    runner = CliRunner()

    result = runner.invoke(
        main,
        [
            str(input_file),
            "--output",
            str(output_file),
        ],
    )

    assert result.exit_code == 1

    assert (
        "Happiness score must be between 0 and 10"
        in result.output
    )

    assert not output_file.exists()


def test_cli_missing_file(tmp_path):
    """Reject a nonexistent input file."""

    missing_file = tmp_path / "not_exist.csv"

    runner = CliRunner()

    result = runner.invoke(
        main,
        [str(missing_file)],
    )

    assert result.exit_code == 2
    assert "does not exist" in result.output


def test_cli_prevent_input_overwrite(tmp_path):
    """Prevent the CLI from overwriting the original CSV."""

    input_file = tmp_path / "sample.csv"

    original_content = HEADER + VALID_ROW

    input_file.write_text(
        original_content,
        encoding="utf-8",
    )

    runner = CliRunner()

    result = runner.invoke(
        main,
        [
            str(input_file),
            "--output",
            str(input_file),
        ],
    )

    assert result.exit_code == 1

    assert (
        "Output file must be different from input file"
        in result.output
    )

    assert (
        input_file.read_text(encoding="utf-8")
        == original_content
    )
