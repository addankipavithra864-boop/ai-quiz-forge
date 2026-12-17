import sqlite3
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from openai import OpenAIError
from pydantic import BaseModel, ConfigDict, Field, field_validator

import ai
import backend
import db


class QuizCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    topic: str = Field(min_length=1, max_length=backend.MAX_TOPIC_LENGTH)
    subject: Literal["DBMS"] = "DBMS"

    @field_validator("topic", mode="before")
    @classmethod
    def trim_topic(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class QuizSubmissionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    answers: list[dict[str, object]]


app = FastAPI(title="AI QuizForge API")


@app.exception_handler(RequestValidationError)
async def request_validation_error_handler(
    request: Request, error: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": "Request validation failed."},
    )


@app.post("/api/quizzes", status_code=201)
def create_quiz(request: QuizCreateRequest) -> dict[str, object]:
    try:
        return backend.create_quiz(topic=request.topic)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except ai.AIConfigurationError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except ai.AIResponseError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except ai.AIServiceError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except OpenAIError as error:
        raise HTTPException(
            status_code=503,
            detail="Quiz generation service is unavailable.",
        ) from error
    except backend.BackendPersistenceError as error:
        raise HTTPException(status_code=500, detail=str(error)) from error
    except backend.BackendNotImplementedError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unexpected quiz generation failure.",
        ) from error


@app.post("/api/quizzes/{attempt_id}/submit")
def submit_quiz_answers(
    attempt_id: str, request: QuizSubmissionRequest
) -> dict[str, object]:
    try:
        return backend.submit_answers(attempt_id, request.answers)
    except db.AttemptNotFoundError as error:
        raise HTTPException(
            status_code=404, detail="Quiz attempt was not found."
        ) from error
    except db.AttemptAlreadySubmittedError as error:
        raise HTTPException(
            status_code=409, detail="Quiz attempt has already been submitted."
        ) from error
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except (sqlite3.Error, RuntimeError) as error:
        raise HTTPException(
            status_code=500, detail="Could not submit quiz answers."
        ) from error


@app.get("/api/attempts/{attempt_id}")
def get_quiz_result(attempt_id: str) -> dict[str, object]:
    if not attempt_id.strip():
        raise HTTPException(status_code=422, detail="Attempt ID must not be empty.")
    try:
        return backend.get_result(attempt_id)
    except db.AttemptNotFoundError as error:
        raise HTTPException(
            status_code=404, detail="Quiz attempt was not found."
        ) from error
    except (sqlite3.Error, RuntimeError, ValueError) as error:
        raise HTTPException(
            status_code=500, detail="Could not retrieve quiz result."
        ) from error
