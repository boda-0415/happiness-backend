from click.testing import CliRunner

from happiness_analysis import __version__
from happiness_analysis.cli import main


def test_cli_version():
    runner = CliRunner()
    result = runner.invoke(main, ["--version"])

    assert result.exit_code == 0
    assert __version__ in result.output
