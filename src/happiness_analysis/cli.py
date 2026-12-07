import click

from happiness_analysis import __version__


@click.command()
@click.version_option(version=__version__)
def main():
    """World Happiness exploratory data analysis."""
    click.echo("Welcome to World Happiness Analysis!")


if __name__ == "__main__":
    main()
