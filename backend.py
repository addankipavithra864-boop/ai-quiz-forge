import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import ai
import db
import rag


QUIZ_QUESTION_COUNT = 10
MAX_TOPIC_LENGTH = 120
MAX_STUDY_NOTES_LENGTH = 10_000


class BackendNotImplementedError(NotImplementedError):
    """Raised when a valid backend operation is not built yet."""


class BackendPersistenceError(RuntimeError):
    """Raised when a quiz cannot be stored safely."""


def _validate_quiz_request(
    topic: str | None, study_notes: str | None
) -> tuple[str | None, str | None]:
    if topic is not None and not isinstance(topic, str):
        raise ValueError("Topic must be text.")
    if study_notes is not None and not isinstance(study_notes, str):
        raise ValueError("Study notes must be text.")

    clean_topic = topic.strip() if topic is not None else ""
    clean_notes = study_notes.strip() if study_notes is not None else ""

    if len(clean_topic) > MAX_TOPIC_LENGTH:
        raise ValueError(f"Topic must be {MAX_TOPIC_LENGTH} characters or fewer.")
    if len(clean_notes) > MAX_STUDY_NOTES_LENGTH:
        raise ValueError(
            f"Study notes must be {MAX_STUDY_NOTES_LENGTH} characters or fewer."
        )
    if not clean_topic and not clean_notes:
        raise ValueError("Provide a topic or study notes to generate a quiz.")

    return clean_topic or None, clean_notes or None


def _validate_attempt_id(attempt_id: str) -> None:
    if not isinstance(attempt_id, str) or not attempt_id.strip():
        raise ValueError("Attempt ID must be a non-empty string.")


def answer_question(
    question: str,
    study_notes: str | None = None,
    documents_dir: str | Path = rag.DOCUMENTS_DIR,
) -> dict[str, object]:
    """Answer a study question using retrieved passages and optional notes."""
    if not isinstance(question, str) or not question.strip():
        raise ValueError("The question must be non-empty text.")
    if study_notes is not None and not isinstance(study_notes, str):
        raise ValueError("Study notes must be text.")
    if study_notes is not None and len(study_notes) > MAX_STUDY_NOTES_LENGTH:
        raise ValueError(
            f"Study notes must be {MAX_STUDY_NOTES_LENGTH} characters or fewer."
        )

    clean_question = question.strip()
    clean_notes = study_notes.strip() if study_notes is not None else None

    passages = rag.search_documents(clean_question, documents_dir)
    answer = ai.answer_question(clean_question, passages, clean_notes)
    source_refs: list[str] = []
    for passage in passages:
        if passage.source_ref in answer and passage.source_ref not in source_refs:
            source_refs.append(passage.source_ref)

    return {"answer": answer, "source_refs": source_refs}


def create_quiz(
    topic: str | None = None,
    study_notes: str | None = None,
    questions: object | None = None,
) -> dict[str, object]:
    """Generate a quiz through AI or save supplied generated questions."""
    clean_topic, clean_notes = _validate_quiz_request(topic, study_notes)
    if questions is None:
        quiz_topic = clean_topic or "DBMS"
        request = f"Generate a 10-question DBMS quiz on {quiz_topic}."
        response = ai.ask_ai(request, study_notes=clean_notes)
        try:
            result = json.loads(response)
        except json.JSONDecodeError as error:
            raise ai.AIResponseError(
                "The AI returned invalid quiz data; no quiz was saved."
            ) from error
        if (
            not isinstance(result, dict)
            or not isinstance(result.get("attempt_id"), str)
            or not result.get("attempt_id").strip()
            or result.get("question_count") != QUIZ_QUESTION_COUNT
            or not isinstance(result.get("questions"), list)
            or len(result["questions"]) != QUIZ_QUESTION_COUNT
        ):
            raise ai.AIResponseError(
                "The AI returned invalid quiz data; no quiz was saved."
            )
        return result
    return save_quiz(clean_topic or "DBMS", questions)


def _validate_questions(
    questions: object,
) -> list[dict[str, object]]:
    if not isinstance(questions, list) or len(questions) != QUIZ_QUESTION_COUNT:
        raise ValueError(f"A quiz must contain exactly {QUIZ_QUESTION_COUNT} questions.")

    required_fields = {
        "question_text",
        "options",
        "correct_option",
        "explanation",
        "topic",
        "source_refs",
    }
    clean_questions: list[dict[str, object]] = []

    for question in questions:
        if not isinstance(question, dict) or set(question) != required_fields:
            raise ValueError(
                "Each question must include question_text, options, correct_option, "
                "explanation, topic, and source_refs."
            )

        clean_question: dict[str, object] = {}
        for field in ("question_text", "explanation", "topic"):
            value = question[field]
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Question {field.replace('_', ' ')} must be text.")
            clean_question[field] = value.strip()

        options = question["options"]
        if not isinstance(options, dict) or set(options) != {"A", "B", "C", "D"}:
            raise ValueError("Each question must have exactly options A, B, C, and D.")
        clean_options: dict[str, str] = {}
        for label, option_text in options.items():
            if not isinstance(option_text, str) or not option_text.strip():
                raise ValueError("Each answer option must be non-empty text.")
            clean_options[label] = option_text.strip()
        clean_question["options"] = clean_options

        correct_option = question["correct_option"]
        if not isinstance(correct_option, str) or correct_option not in {
            "A",
            "B",
            "C",
            "D",
        }:
            raise ValueError("Correct options must be A, B, C, or D.")
        clean_question["correct_option"] = correct_option

        source_refs = question["source_refs"]
        if not isinstance(source_refs, list) or any(
            not isinstance(source, str) or not source.strip()
            for source in source_refs
        ):
            raise ValueError("Source references must be a list of non-empty strings.")
        clean_question["source_refs"] = [source.strip() for source in source_refs]
        clean_questions.append(clean_question)

    return clean_questions


def save_quiz(
    topic: str | None,
    questions: object,
    subject: str = "DBMS",
    db_path: str | Path = db.DEFAULT_DB_PATH,
) -> dict[str, object]:
    """Validate and save a generated quiz without exposing its answer key."""
    clean_topic, _ = _validate_quiz_request(topic, None)
    if clean_topic is None:
        raise ValueError("A topic is required to save a quiz.")
    if not isinstance(subject, str) or not subject.strip():
        raise ValueError("Subject must be non-empty text.")

    clean_questions = _validate_questions(questions)
    try:
        return db.save_quiz(
            attempt_id=str(uuid4()),
            subject=subject.strip(),
            topic=clean_topic,
            questions=clean_questions,
            created_at=datetime.now(timezone.utc).isoformat(),
            db_path=db_path,
        )
    except (sqlite3.Error, OSError) as error:
        raise BackendPersistenceError(
            "The quiz could not be stored in SQLite."
        ) from error


def submit_answers(
    attempt_id: str,
    answers: list[dict[str, object]],
    db_path: str | Path = db.DEFAULT_DB_PATH,
) -> dict[str, object]:
    """Validate quiz answers and submit them for evaluation."""
    _validate_attempt_id(attempt_id)

    if not isinstance(answers, list) or len(answers) != QUIZ_QUESTION_COUNT:
        raise ValueError(
            f"Submit exactly {QUIZ_QUESTION_COUNT} answers as a list."
        )

    seen_question_ids: set[int] = set()
    for answer in answers:
        if not isinstance(answer, dict):
            raise ValueError("Each answer must be an object.")
        if set(answer) != {"question_id", "selected_option"}:
            raise ValueError(
                "Each answer must contain only question_id and selected_option."
            )

        question_id = answer["question_id"]
        if (
            not isinstance(question_id, int)
            or isinstance(question_id, bool)
            or question_id < 1
        ):
            raise ValueError("Question IDs must be positive integers.")
        if question_id in seen_question_ids:
            raise ValueError("Question IDs must not be duplicated.")
        seen_question_ids.add(question_id)

        selected_option = answer["selected_option"]
        if not isinstance(selected_option, str) or selected_option not in {
            "A",
            "B",
            "C",
            "D",
        }:
            raise ValueError("Selected options must be A, B, C, or D.")

    attempt, questions, _ = db.get_attempt_data(attempt_id, db_path)
    if attempt["status"] == "completed":
        raise db.AttemptAlreadySubmittedError(
            "This quiz attempt has already been submitted."
        )
    if len(questions) != QUIZ_QUESTION_COUNT:
        raise db.InvalidSubmissionError("The saved quiz does not contain 10 questions.")

    answers_by_id = {answer["question_id"]: answer for answer in answers}
    expected_ids = {question["question_id"] for question in questions}
    if set(answers_by_id) != expected_ids:
        raise db.InvalidSubmissionError(
            "Answers must include each question in this attempt exactly once."
        )

    answer_records: list[dict[str, object]] = []
    score = 0
    for question in questions:
        answer = answers_by_id[question["question_id"]]
        is_correct = answer["selected_option"] == question["correct_option"]
        score += int(is_correct)
        answer_records.append(
            {
                "question_id": question["question_id"],
                "selected_option": answer["selected_option"],
                "is_correct": is_correct,
            }
        )

    db.complete_attempt(
        attempt_id=attempt_id,
        answer_records=answer_records,
        score=score,
        completed_at=datetime.now(timezone.utc).isoformat(),
        db_path=db_path,
    )
    return get_result(attempt_id, db_path)


def get_result(
    attempt_id: str, db_path: str | Path = db.DEFAULT_DB_PATH
) -> dict[str, object]:
    """Retrieve a saved quiz result by its attempt ID."""
    _validate_attempt_id(attempt_id)
    attempt, questions, answers = db.get_attempt_data(attempt_id, db_path)
    safe_questions = [
        {
            "question_id": question["question_id"],
            "position": question["position"],
            "question_text": question["question_text"],
            "options": json.loads(question["options_json"]),
            "source_refs": json.loads(question["source_refs_json"]),
        }
        for question in questions
    ]

    if attempt["status"] == "in_progress":
        if len(questions) != attempt["total_questions"]:
            raise RuntimeError("The saved quiz is incomplete.")
        return {
            "attempt_id": attempt["attempt_id"],
            "subject": attempt["subject"],
            "topic": attempt["topic"],
            "status": attempt["status"],
            "total_questions": attempt["total_questions"],
            "questions": safe_questions,
        }

    if attempt["status"] != "completed":
        raise RuntimeError("The saved quiz has an invalid status.")
    if len(questions) != attempt["total_questions"] or len(answers) != len(questions):
        raise RuntimeError("The saved quiz result is incomplete.")

    answers_by_id = {answer["question_id"]: answer for answer in answers}
    score = sum(bool(answer["is_correct"]) for answer in answers)
    if score != attempt["score"]:
        raise RuntimeError("The saved quiz score does not match its answers.")

    review: list[dict[str, object]] = []
    weak_areas: list[str] = []
    chart_by_topic: dict[str, dict[str, object]] = {}
    for question in questions:
        answer = answers_by_id.get(question["question_id"])
        if answer is None:
            raise RuntimeError("The saved quiz result is incomplete.")
        is_correct = bool(answer["is_correct"])
        review.append(
            {
                "question_id": question["question_id"],
                "selected_option": answer["selected_option"],
                "correct_option": question["correct_option"],
                "is_correct": is_correct,
                "explanation": question["explanation"],
            }
        )
        topic = question["topic"]
        chart_entry = chart_by_topic.setdefault(
            topic, {"label": topic, "correct": 0, "total": 0}
        )
        chart_entry["total"] = int(chart_entry["total"]) + 1
        if is_correct:
            chart_entry["correct"] = int(chart_entry["correct"]) + 1
        elif topic not in weak_areas:
            weak_areas.append(topic)

    total_questions = attempt["total_questions"]
    return {
        "attempt_id": attempt["attempt_id"],
        "status": attempt["status"],
        "score": score,
        "total_questions": total_questions,
        "percentage": round(score * 100 / total_questions, 1),
        "weak_areas": weak_areas,
        "chart_data": list(chart_by_topic.values()),
        "review": review,
    }
