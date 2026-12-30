"""FastAPI interface for the Week 2 landing-page A/B-test results."""

# import json
import csv
import os
from datetime import date
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parent.parent
# DEFAULT_METRICS_FILE = PROJECT_ROOT / "data" / "experiment_metrics.json"
DEFAULT_METRICS_FILE = PROJECT_ROOT / "data" / "processed" / "ab_effect_estimate.csv"

app = FastAPI(
    title="Landing Page A/B Test API",
    description="Read the Week 2 A/B-test results through HTTP endpoints.",
    version="0.1.0",
)


class ExperimentMetrics(BaseModel):
    """Validated metrics produced by the A/B-test pipeline."""

    experiment_id: str
    baseline_landing_page: str
    variant_landing_page: str
    utm_source: str
    utm_campaign: str
    end_date_exclusive: date
    bounce_rate_reduction_pp: float
    relative_bounce_reduction_pct: float
    ci95_lower_pp: float
    ci95_upper_pp: float


class ExperimentSummary(BaseModel):
    experiment_id: str
    baseline: str
    variant: str
    status: str


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)


# def load_metrics() -> ExperimentMetrics:
#     """Load a snapshot; override location with AB_TEST_METRICS_PATH."""

#     path = Path(
#         os.getenv("AB_TEST_METRICS_PATH", str(DEFAULT_METRICS_FILE))
#     ).expanduser()

#     try:
#         payload = json.loads(path.read_text(encoding="utf-8"))
#         return ExperimentMetrics.model_validate(payload)
#     except (OSError, ValueError) as exc:
#         raise HTTPException(
#             status_code=503,
#             detail="Experiment metrics are unavailable or invalid.",
#         ) from exc


def load_metrics() -> ExperimentMetrics:
    """Load the latest A/B-test results from the Week 2 CSV."""

    path = Path(
        os.getenv("AB_TEST_METRICS_PATH", str(DEFAULT_METRICS_FILE))
    ).expanduser()

    try:
        with path.open(newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            row = next(reader, None)

        if row is None:
            raise ValueError("Metrics CSV is empty")

        return ExperimentMetrics.model_validate(
            {
                "experiment_id": "home-vs-lander-1",
                "baseline_landing_page": "/home",
                "variant_landing_page": "/lander-1",
                "utm_source": "gsearch",
                "utm_campaign": "nonbrand",
                "end_date_exclusive": "2012-07-28",
                **row,
            }
        )

    except (OSError, ValueError, csv.Error) as exc:
        raise HTTPException(
            status_code=503,
            detail="Experiment metrics are unavailable or invalid.",
        ) from exc


@app.get("/health")
def health() -> dict[str, str]:
    """Basic service health check."""

    return {"status": "ok"}


@app.get("/metrics", response_model=ExperimentMetrics)
def metrics() -> ExperimentMetrics:
    """Return the experiment's statistical results."""

    return load_metrics()


@app.get("/experiments", response_model=list[ExperimentSummary])
def experiments() -> list[ExperimentSummary]:
    """List experiments currently represented by the metrics snapshot."""

    result = load_metrics()
    return [
        ExperimentSummary(
            experiment_id=result.experiment_id,
            baseline=result.baseline_landing_page,
            variant=result.variant_landing_page,
            status="completed",
        )
    ]


@app.post("/ask", status_code=501)
def ask(request: AskRequest) -> None:
    """Week 6 placeholder: request is validated, but LLM isn't connected."""

    raise HTTPException(
        status_code=501,
        detail="The /ask feature will be implemented in Week 6.",
    )
