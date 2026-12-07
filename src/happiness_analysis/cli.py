
"""Command-line interface for World Happiness Analysis."""

import json
from pathlib import Path

import click

from happiness_analysis import __version__
from happiness_analysis.analysis import analyze


@click.command()
@click.version_option(version=__version__)
@click.argument(
    "input_file",
    type=click.Path(
        exists=True,
        file_okay=True,
        dir_okay=False,
        readable=True,
        path_type=Path,
    ),
)
@click.option(
    "--output",
    "-o",
    type=click.Path(
        dir_okay=False,
        path_type=Path,
    ),
    default=None,
    help="Path to save the analysis results as JSON.",
)
def main(input_file, output):
    """Perform exploratory data analysis on a World Happiness CSV."""

    try:
        # Prevent overwriting the original input file
        if (
            output is not None
            and output.resolve() == input_file.resolve()
        ):
            raise ValueError(
                "Output file must be different from input file."
            )

        # Run the complete EDA pipeline
        result = analyze(input_file)

        # Convert analysis results to JSON
        json_result = json.dumps(
            result,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
            sort_keys=True,
        )

        if output is not None:

            # Create output directory if necessary
            output.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            # Save JSON results
            output.write_text(
                json_result + "\n",
                encoding="utf-8",
            )

            click.echo("Analysis completed successfully.")
            click.echo(f"Output saved to: {output}")

        else:

            # Print JSON directly to Terminal
            click.echo(json_result)

    except (ValueError, OSError) as exc:

        raise click.ClickException(str(exc)) from exc


if __name__ == "__main__":
    main()
