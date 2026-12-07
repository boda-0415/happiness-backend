
"""Data loading and validation for World Happiness EDA."""

import pandas as pd


REQUIRED_COLUMNS = [
    "Entity",
    "Code",
    "Year",
    "Self-reported life satisfaction",
]

COLUMN_MAPPING = {
    "Entity": "country",
    "Code": "code",
    "Year": "year",
    "Self-reported life satisfaction": "happiness",
}


def load_data(source):
    """Load a World Happiness CSV file."""
    try:
        df = pd.read_csv(
            source,
            dtype=str,
            keep_default_na=False,
        )
    except pd.errors.EmptyDataError as exc:
        raise ValueError("CSV file is empty.") from exc
    except pd.errors.ParserError as exc:
        raise ValueError("Invalid CSV format.") from exc

    return df


def validate_data(df):
    """Validate and standardize World Happiness data."""

    # 1. Check required columns
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # 2. Check whether the dataset is empty
    if df.empty:
        raise ValueError("Dataset contains no rows.")

    # 3. Select and rename columns
    df = df[REQUIRED_COLUMNS].copy()
    df = df.rename(columns=COLUMN_MAPPING)

    # 4. Check country names and codes
    for col in ["country", "code"]:
        df[col] = (
            df[col].astype("string").str.strip().fillna("")
        )

        if df[col].eq("").any():
            raise ValueError(
                f"{col} contains missing values."
            )

    # 5. Validate year
    year = (
        df["year"].astype("string").str.strip().fillna("")
    )

    if not year.str.fullmatch(r"[0-9]{4}").all():
        raise ValueError("Year must be a four-digit integer.")

    df["year"] = year.astype(int)

    if (df["year"] <= 0).any():
        raise ValueError("Year must be positive.")

    # 6. Validate happiness score
    raw_score = (
        df["happiness"]
        .astype("string")
        .str.strip()
        .fillna("")
    )

    score = pd.to_numeric(raw_score, errors="coerce")

    invalid_score = raw_score.ne("") & score.isna()

    if invalid_score.any():
        raise ValueError("Happiness score must be numeric.")

    observed_score = score.dropna()

    if not observed_score.between(0, 10).all():
        raise ValueError(
            "Happiness score must be between 0 and 10."
        )

    df["happiness"] = score.astype(float)

    # 7. Check duplicate country-year observations
    if df.duplicated(subset=["country", "year"]).any():
        raise ValueError(
            "Duplicate country-year observations found."
        )

    return df


# Regional and income-group aggregates
AGGREGATE_CODES = {
    "OWID_AFR",
    "OWID_ASI",
    "OWID_EUR",
    "OWID_NAM",
    "OWID_SAM",
    "OWID_OCE",
    "OWID_WRL",
    "OWID_HIC",
    "OWID_UMC",
    "OWID_LMC",
    "OWID_LIC",
}


def clean_data(df):
    """Clean validated World Happiness data."""

    df = df.copy()

    # 1. Record the original number of rows
    original_rows = len(df)

    # 2. Remove regional and income-group aggregates
    aggregate_mask = df["code"].isin(AGGREGATE_CODES)

    removed_aggregates = int(aggregate_mask.sum())

    df = df.loc[~aggregate_mask].copy()

    # 3. Remove missing happiness scores
    removed_missing = int(df["happiness"].isna().sum())

    df = df.dropna(subset=["happiness"])

    # 4. Check whether any valid observations remain
    if df.empty:
        raise ValueError("No valid observations remain after cleaning.")

    # 5. Sort data for reproducibility
    df = df.sort_values(
        by=["country", "year"]
    ).reset_index(drop=True)

    # 6. Create cleaning report
    cleaning_report = {
        "original_rows": original_rows,
        "removed_aggregates": removed_aggregates,
        "removed_missing": removed_missing,
        "cleaned_rows": len(df),
        "number_of_countries": int(df["country"].nunique()),
        "min_year": int(df["year"].min()),
        "max_year": int(df["year"].max()),
    }

    return df, cleaning_report


def summary_statistics(df):
    """Calculate descriptive statistics for each year."""

    results = []

    for year, group in df.groupby("year", sort=True):

        scores = group["happiness"]
        stats = scores.describe()

        results.append({
            "year": int(year),
            "count": int(stats["count"]),
            "mean": float(stats["mean"]),
            "std": (
                float(stats["std"])
                if pd.notna(stats["std"])
                else None
            ),
            "min": float(stats["min"]),
            "q1": float(stats["25%"]),
            "median": float(stats["50%"]),
            "q3": float(stats["75%"]),
            "max": float(stats["max"]),
        })

    return results


def happiness_distribution(df):
    """Calculate histogram frequencies for each year."""

    results = []

    for year, group in df.groupby("year", sort=True):

        scores = group["happiness"]
        bins = []

        for lower in range(10):

            upper = lower + 1

            if upper == 10:
                mask = (
                    (scores >= lower)
                    & (scores <= upper)
                )
            else:
                mask = (
                    (scores >= lower)
                    & (scores < upper)
                )

            bins.append({
                "lower": lower,
                "upper": upper,
                "count": int(mask.sum()),
            })

        results.append({
            "year": int(year),
            "bins": bins,
        })

    return results


def country_ranking(df, top_n=10):
    """Calculate top and bottom country rankings."""

    results = []

    for year, group in df.groupby("year", sort=True):

        top = group.sort_values(
            ["happiness", "country"],
            ascending=[False, True],
        ).head(top_n)

        bottom = group.sort_values(
            ["happiness", "country"],
            ascending=[True, True],
        ).head(top_n)

        results.append({
            "year": int(year),
            "top": top[
                ["country", "happiness"]
            ].to_dict(orient="records"),
            "bottom": bottom[
                ["country", "happiness"]
            ].to_dict(orient="records"),
        })

    return results


def happiness_trends(df):
    """Prepare happiness trends for each country."""

    return (
        df[["country", "year", "happiness"]]
        .sort_values(["country", "year"])
        .to_dict(orient="records")
    )


def yearly_boxplot(df):
    """Calculate Tukey boxplot statistics for each year."""

    results = []

    for year, group in df.groupby("year", sort=True):

        scores = group["happiness"]

        q1 = float(scores.quantile(0.25))
        median = float(scores.median())
        q3 = float(scores.quantile(0.75))

        iqr = q3 - q1

        lower_limit = q1 - 1.5 * iqr
        upper_limit = q3 + 1.5 * iqr

        mask = scores.between(
            lower_limit,
            upper_limit,
        )

        inliers = scores[mask]
        outliers = scores[~mask]

        results.append({
            "year": int(year),
            "q1": q1,
            "median": median,
            "q3": q3,
            "iqr": iqr,
            "lower_whisker": float(inliers.min()),
            "upper_whisker": float(inliers.max()),
            "outliers": sorted(outliers.tolist()),
        })

    return results


def analyze(source):
    """Run the complete World Happiness EDA pipeline."""

    raw_df = load_data(source)

    validated_df = validate_data(raw_df)

    cleaned_df, cleaning_report = clean_data(
        validated_df
    )

    return {
        "cleaning_report": cleaning_report,
        "available_years": sorted(
            cleaned_df["year"].unique().tolist()
        ),
        "available_countries": sorted(
            cleaned_df["country"].unique().tolist()
        ),
        "summary_statistics": summary_statistics(
            cleaned_df
        ),
        "histogram": happiness_distribution(
            cleaned_df
        ),
        "country_ranking": country_ranking(
            cleaned_df
        ),
        "country_trends": happiness_trends(
            cleaned_df
        ),
        "yearly_boxplot": yearly_boxplot(
            cleaned_df
        ),
    }
