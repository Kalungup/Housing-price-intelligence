
from contextlib import asynccontextmanager

import pandas as pd
from fastapi import FastAPI, Request

from src.models.predict import load_model
from api.schemas import PropertyInput, PredictionResponse
from src.explainability.explanations import explain_prediction

import logging
import time
import uuid

from src.monitoring.logging_config import (
    configure_logging,
    get_logger
)
configure_logging()
logger = get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the model once when the API starts
    app.state.model = load_model()

    yield

    # Clean up when the API shuts down
    app.state.model = None


app = FastAPI(
    title="Stockholm Housing Price Intelligence API",
    description="An ML-powered housing price prediction service.",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def home():
    return {
        "message": "Stockholm Housing Price Intelligence API",
        "status": "running"
    }


@app.get("/health")
def health(request: Request):
    return {
        "status": "healthy",
        "model_loaded": request.app.state.model is not None
    }


@app.post(
    "/predict",
    response_model=PredictionResponse
)
def predict_property(
    property_data: PropertyInput,
    request: Request
):
    model = request.app.state.model

    input_data = pd.DataFrame(
        [property_data.model_dump()]
    )

    prediction = model.predict(input_data)[0]

    logger.info(
        "prediction_generated request_id=%s",
        request.state.request_id
    )

    return PredictionResponse(
        predicted_price_sek=round(float(prediction), 2)
    )

@app.post("/explain")
def explain_property(
    property_data: PropertyInput,
    request: Request
):
    model = request.app.state.model

    explanation = explain_prediction(
        model,
        property_data.model_dump()
    )

    logger.info(
        "explanation_generated request_id=%s",
        request.state.request_id
        )   

    return explanation

@app.middleware("http")
async def monitor_requests(request: Request, call_next):

    # Generate a unique ID for this request
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    # Start measuring request processing time
    start_time = time.perf_counter()

    try:
        response = await call_next(request)

        # Calculate processing time in milliseconds
        duration_ms = (time.perf_counter() - start_time) * 1000

        # Attach monitoring information to the response
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"

        # Log according to HTTP status
        log_message = (
            "request_completed request_id=%s method=%s "
            "path=%s status_code=%s latency_ms=%.2f"
        )

        log_args = (
            request_id,
            request.method,
            request.url.path,
            response.status_code,
            duration_ms
        )

        if response.status_code >= 500:
            logger.error(log_message, *log_args)
        elif response.status_code >= 400:
            logger.warning(log_message, *log_args)
        else:
            logger.info(log_message, *log_args)

        return response

    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000

        logger.exception(
            "request_failed request_id=%s method=%s "
            "path=%s latency_ms=%.2f",
            request_id,
            request.method,
            request.url.path,
            duration_ms
        )

        raise