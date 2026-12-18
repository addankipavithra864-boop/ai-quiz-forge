import sqlite3

import streamlit as st

import ai
import backend
import db


st.set_page_config(page_title="AI QuizForge")

st.title("AI QuizForge")
st.write("Study any topic with questions and quizzes grounded in course materials.")


def show_ai_error(error: Exception) -> None:
    st.error(str(error))


def clear_quiz_state() -> None:
    for key in list(st.session_state.keys()):
        if key.startswith("answer_"):
            del st.session_state[key]
    st.session_state.quiz = None
    st.session_state.quiz_result = None


if "quiz" not in st.session_state:
    st.session_state.quiz = None

if "quiz_result" not in st.session_state:
    st.session_state.quiz_result = None


study_tab, quiz_tab = st.tabs(["Study question", "Generate quiz"])


# STUDY QUESTION SECTION
with study_tab:

    question = st.text_area(
        "Ask a question",
        placeholder="For example: What is database normalization?",
        key="study_question",
    )

    study_notes = st.text_area(
        "Optional pasted study notes",
        placeholder="Paste notes to use as context for one request.",
        help="Do not include personal or sensitive information.",
        key="study_notes",
    )

    if st.button("Ask QuizForge"):

        if not question.strip():
            st.error("Enter a question.")

        else:
            try:
                result = backend.answer_question(
                    question,
                    study_notes.strip() or None,
                )

                st.write(result["answer"])

                if result["source_refs"]:
                    st.caption(
                        "Sources: " + ", ".join(result["source_refs"])
                    )

            except ai.AIConfigurationError as error:
                show_ai_error(error)

            except ai.AIServiceError as error:
                show_ai_error(error)

            except ai.AIResponseError as error:
                show_ai_error(error)

            except sqlite3.Error:
                st.error(
                    "Question retrieval encountered a database error."
                )


# GENERATE QUIZ SECTION
with quiz_tab:

    quiz_topic = st.text_input(
        "Quiz topic",
        placeholder="For example: SQL joins",
        key="quiz_topic",
    )

    quiz_notes = st.text_area(
        "Optional pasted study notes",
        placeholder="Paste notes to generate a quiz from one request.",
        help="Raw pasted notes are not stored.",
        key="quiz_notes",
    )

    if st.button("Generate quiz"):

        if not quiz_topic.strip() and not quiz_notes.strip():
            st.error("Enter a quiz topic or paste study notes.")

        else:
            try:
                clear_quiz_state()

                generated = backend.create_quiz(
                    topic=quiz_topic.strip() or None,
                    study_notes=quiz_notes.strip() or None,
                )

                st.session_state.quiz = generated

                st.success("Quiz generated successfully.")

            except ai.AIConfigurationError as error:
                show_ai_error(error)

            except ai.AIServiceError as error:
                show_ai_error(error)

            except ai.AIResponseError as error:
                show_ai_error(error)

            except backend.BackendPersistenceError as error:
                show_ai_error(error)

            except sqlite3.Error:
                st.error("SQLite could not store the quiz.")

    # DISPLAY QUIZ
    quiz = st.session_state.quiz

    if quiz:

        # Only Quiz heading (No DBMS or subject name)
        st.subheader("Quiz")

        for question in quiz["questions"]:

            st.markdown(
                f"{question['position']}. {question['question_text']}"
            )

            options = question["options"]
            labels = ["A", "B", "C", "D"]

            st.radio(
                f"Question {question['position']} answer",
                labels,
                format_func=lambda label, options=options: (
                    f"{label}. {options[label]}"
                ),
                key=f"answer_{question['question_id']}",
                index=None,
                label_visibility="collapsed",
            )

        # SUBMIT QUIZ
        if st.button("Submit quiz"):

            missing = [
                question["position"]
                for question in quiz["questions"]
                if (
                    f"answer_{question['question_id']}"
                    not in st.session_state
                    or st.session_state[
                        f"answer_{question['question_id']}"
                    ] is None
                )
            ]

            if missing:

                st.error(
                    "Answer questions: "
                    + ", ".join(str(position) for position in missing)
                    + "."
                )

            else:

                answers = [
                    {
                        "question_id": question["question_id"],
                        "selected_option": st.session_state[
                            f"answer_{question['question_id']}"
                        ],
                    }
                    for question in quiz["questions"]
                ]

                try:
                    st.session_state.quiz_result = (
                        backend.submit_answers(
                            quiz["attempt_id"],
                            answers,
                        )
                    )

                except db.AttemptAlreadySubmittedError as error:
                    show_ai_error(error)

                except db.AttemptNotFoundError as error:
                    show_ai_error(error)

                except (
                    db.InvalidSubmissionError,
                    ValueError,
                ) as error:
                    show_ai_error(error)

                except sqlite3.Error:
                    st.error(
                        "SQLite could not save the submitted answers."
                    )

    # QUIZ RESULT SECTION
    result = st.session_state.quiz_result

    if result:

        st.divider()

        st.subheader("Quiz result")

        st.metric(
            "Score",
            f"{result['score']} / {result['total_questions']}"
        )

        st.write(f"Percentage: {result['percentage']}%")

        if result["weak_areas"]:
            st.write(
                "Weak areas: " + ", ".join(result["weak_areas"])
            )
        else:
            st.write("Weak areas: None")

        # SCORE CHART
        chart_data = {
            "Topic": [
                entry["label"]
                for entry in result["chart_data"]
            ],
            "Correct": [
                entry["correct"]
                for entry in result["chart_data"]
            ],
            "Total": [
                entry["total"]
                for entry in result["chart_data"]
            ],
        }

        st.bar_chart(
            chart_data,
            x="Topic",
            y=["Correct", "Total"],
        )

        # ANSWER REVIEW
        st.subheader("Review")

        for item in result["review"]:

            status = (
                "Correct"
                if item["is_correct"]
                else "Incorrect"
            )

            st.markdown(
                f"**Question {item['question_id']}: {status}**  \n"
                f"Correct option: {item['correct_option']}  \n"
                f"{item['explanation']}"
            )