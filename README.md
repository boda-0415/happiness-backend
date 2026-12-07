# World Happiness Explorer — Backend

## Project Overview

This project is developed for the 3R course final presentation.

The goal is to build a reproducible exploratory data analysis (EDA) application for the World Happiness dataset.

## Data Source

- Source: Our World in Data
- Dataset: Self-reported life satisfaction
- URL: https://ourworldindata.org/grapher/happiness-cantril-ladder
- CSV: https://ourworldindata.org/grapher/happiness-cantril-ladder.csv

Download the CSV file and save it as `data/happiness-cantril-ladder.csv`.

## Planned Analysis

- Descriptive statistics
- Histogram of happiness scores
- Top and bottom country rankings
- Happiness trends by country
- Yearly boxplots

## Technologies

- Python 3.12
- Pandas
- NumPy
- Click
- pytest
- FastAPI
- Streamlit
- Docker
- GitHub Actions

## Project Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -c requirements.txt -e ".[dev,test]"
```

## Testing

```bash
python -m pytest
```

## Docker

```bash
make docker-build
make docker-test
```

## Project Status

Under development.