
"""FastAPI backend for World Happiness Explorer."""

from fastapi import FastAPI, File, HTTPException, UploadFile

from happiness_analysis import __version__
from happiness_analysis.analysis import analyze


app = FastAPI(
    title="World Happiness Explorer API",
    description=(
        "Upload a World Happiness CSV file "
        "and receive exploratory data analysis results."
    ),
    version=__version__,
)


@app.get("/health")
def health():
    """Check whether the backend is running."""

    return {"status": "ok"}


@app.post("/predict")
def predict(file: UploadFile = File(...)):
    """Analyze an uploaded World Happiness CSV file."""

    try:
        result = analyze(file.file)

        return result

    except ValueError as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

