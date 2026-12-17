import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


DEFAULT_DB_PATH = Path(__file__).resolve().parent / "quizforge.db"

SCHEMA_STATEMENTS = (
    """
    CREATE TABLE IF NOT EXISTS quiz_attempts (
        attempt_id TEXT PRIMARY KEY,
        subject TEXT NOT NULL,
        topic TEXT NOT NULL,
        status TEXT NOT NULL CHECK (status IN ('in_progress', 'completed')),
        score INTEGER CHECK (score IS NULL OR score >= 0),
        total_questions INTEGER NOT NULL CHECK (total_questions = 10),
        created_at TEXT NOT NULL,
        completed_at TEXT,
        CHECK (
            (status = 'in_progress' AND score IS NULL AND completed_at IS NULL)
            OR
            (status = 'completed' AND score IS NOT NULL AND completed_at IS NOT NULL)
        )
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS quiz_questions (
        question_id INTEGER PRIMARY KEY AUTOINCREMENT,
        attempt_id TEXT NOT NULL REFERENCES quiz_attempts(attempt_id)
            ON DELETE CASCADE,
        position INTEGER NOT NULL CHECK (position BETWEEN 1 AND 10),
        question_text TEXT NOT NULL,
        options_json TEXT NOT NULL,
        correct_option TEXT NOT NULL CHECK (correct_option IN ('A', 'B', 'C', 'D')),
        explanation TEXT NOT NULL,
        topic TEXT NOT NULL,
        source_refs_json TEXT NOT NULL,
        UNIQUE (attempt_id, position)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS quiz_answers (
        answer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        question_id INTEGER NOT NULL UNIQUE REFERENCES quiz_questions(question_id)
            ON DELETE CASCADE,
        selected_option TEXT NOT NULL CHECK (selected_option IN ('A', 'B', 'C', 'D')),
        is_correct INTEGER NOT NULL CHECK (is_correct IN (0, 1)),
        answered_at TEXT NOT NULL
    )
    """,
)


class AttemptNotFoundError(LookupError):
    """Raised when an attempt ID does not exist."""


class AttemptAlreadySubmittedError(RuntimeError):
    """Raised when an attempt has already been completed."""


class InvalidSubmissionError(ValueError):
    """Raised when submitted answers do not match an attempt's questions."""


@contextmanager
def get_connection(
    db_path: str | Path = DEFAULT_DB_PATH,
) -> Iterator[sqlite3.Connection]:
    """Open a database connection that commits or rolls back and always closes."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(path)
    try:
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database(db_path: str | Path = DEFAULT_DB_PATH) -> None:
    """Create the quiz tables if they do not already exist."""
    with get_connection(db_path) as connection:
        for statement in SCHEMA_STATEMENTS:
            connection.execute(statement)


def save_quiz(
    attempt_id: str,
    subject: str,
    topic: str,
    questions: list[dict[str, object]],
    created_at: str,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> dict[str, object]:
    """Save a validated quiz and return its safe, in-progress question data."""
    initialize_database(db_path)
    safe_questions: list[dict[str, object]] = []

    with get_connection(db_path) as connection:
        connection.execute(
            """
            INSERT INTO quiz_attempts
                (attempt_id, subject, topic, status, score, total_questions,
                 created_at, completed_at)
            VALUES (?, ?, ?, 'in_progress', NULL, ?, ?, NULL)
            """,
            (attempt_id, subject, topic, len(questions), created_at),
        )

        for position, question in enumerate(questions, start=1):
            cursor = connection.execute(
                """
                INSERT INTO quiz_questions
                    (attempt_id, position, question_text, options_json,
                     correct_option, explanation, topic, source_refs_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    attempt_id,
                    position,
                    question["question_text"],
                    json.dumps(question["options"]),
                    question["correct_option"],
                    question["explanation"],
                    question["topic"],
                    json.dumps(question["source_refs"]),
                ),
            )
            safe_questions.append(
                {
                    "question_id": cursor.lastrowid,
                    "position": position,
                    "question_text": question["question_text"],
                    "options": question["options"],
                    "source_refs": question["source_refs"],
                }
            )

    return {
        "attempt_id": attempt_id,
        "subject": subject,
        "topic": topic,
        "question_count": len(safe_questions),
        "questions": safe_questions,
    }


def get_attempt_data(
    attempt_id: str, db_path: str | Path = DEFAULT_DB_PATH
) -> tuple[dict[str, object], list[dict[str, object]], list[dict[str, object]]]:
    """Load an attempt and its internal question and answer data."""
    initialize_database(db_path)
    with get_connection(db_path) as connection:
        attempt = connection.execute(
            "SELECT * FROM quiz_attempts WHERE attempt_id = ?",
            (attempt_id,),
        ).fetchone()
        if attempt is None:
            raise AttemptNotFoundError("Quiz attempt was not found.")

        questions = connection.execute(
            """
            SELECT question_id, position, question_text, options_json,
                   correct_option, explanation, topic, source_refs_json
            FROM quiz_questions
            WHERE attempt_id = ?
            ORDER BY position
            """,
            (attempt_id,),
        ).fetchall()
        answers = connection.execute(
            """
            SELECT question_id, selected_option, is_correct, answered_at
            FROM quiz_answers
            WHERE question_id IN (
                SELECT question_id FROM quiz_questions WHERE attempt_id = ?
            )
            ORDER BY question_id
            """,
            (attempt_id,),
        ).fetchall()

    return (
        dict(attempt),
        [dict(question) for question in questions],
        [dict(answer) for answer in answers],
    )


def complete_attempt(
    attempt_id: str,
    answer_records: list[dict[str, object]],
    score: int,
    completed_at: str,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> None:
    """Atomically save answers and mark an attempt completed."""
    initialize_database(db_path)
    with get_connection(db_path) as connection:
        connection.execute("BEGIN IMMEDIATE")
        attempt = connection.execute(
            "SELECT status, total_questions FROM quiz_attempts WHERE attempt_id = ?",
            (attempt_id,),
        ).fetchone()
        if attempt is None:
            raise AttemptNotFoundError("Quiz attempt was not found.")
        if attempt["status"] == "completed":
            raise AttemptAlreadySubmittedError(
                "This quiz attempt has already been submitted."
            )

        question_rows = connection.execute(
            "SELECT question_id FROM quiz_questions WHERE attempt_id = ?",
            (attempt_id,),
        ).fetchall()
        question_ids = {row["question_id"] for row in question_rows}
        answer_ids = [record["question_id"] for record in answer_records]
        if (
            len(question_ids) != attempt["total_questions"]
            or len(answer_ids) != attempt["total_questions"]
            or len(set(answer_ids)) != len(answer_ids)
            or set(answer_ids) != question_ids
        ):
            raise InvalidSubmissionError(
                "Answers must include each question in this attempt exactly once."
            )

        if score != sum(bool(record["is_correct"]) for record in answer_records):
            raise ValueError("Score does not match the evaluated answers.")

        for record in answer_records:
            connection.execute(
                """
                INSERT INTO quiz_answers
                    (question_id, selected_option, is_correct, answered_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    record["question_id"],
                    record["selected_option"],
                    int(bool(record["is_correct"])),
                    completed_at,
                ),
            )

        result = connection.execute(
            """
            UPDATE quiz_attempts
            SET status = 'completed', score = ?, completed_at = ?
            WHERE attempt_id = ? AND status = 'in_progress'
            """,
            (score, completed_at, attempt_id),
        )
        if result.rowcount != 1:
            raise AttemptAlreadySubmittedError(
                "This quiz attempt has already been submitted."
            )
