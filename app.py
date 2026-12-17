import sqlite3

import streamlit as st

import ai
import backend


st.set_page_config(page_title="AI QuizForge")

st.title("AI QuizForge")
st.write(
    "Study DBMS with questions and quizzes grounded in course materials."
)

st.text_area(
    "Ask a DBMS question",
    placeholder="For example: What is database normalization?",
    key="question",
)

st.text_area(
    "Optional pasted study notes",
    placeholder="Paste notes to use as context for one request.",
    help="Do not include personal or sensitive information.",
    key="study_notes",
)

quiz_topic = st.text_input(
    "DBMS quiz topic",
    placeholder="For example: SQL joins",
)


def show_ai_error(error: Exception) -> None:
    st.error(str(error))


if st.button("Ask QuizForge"):
    question = st.session_state.question.strip()
    if not question:
        st.error("Enter a DBMS question.")
    else:
        try:
            result = backend.answer_question(
                question,
                st.session_state.study_notes.strip() or None,
            )
            st.write(result["answer"])
            if result["source_refs"]:
                st.caption("Sources: " + ", ".join(result["source_refs"]))
        except ai.AIConfigurationError as error:
            show_ai_error(error)
        except ai.AIServiceError as error:
            show_ai_error(error)
        except ai.AIResponseError as error:
            show_ai_error(error)
        except sqlite3.Error:
            st.error("Question retrieval encountered a database error.")

if st.button("Generate DBMS quiz"):
    if not quiz_topic.strip():
        st.error("Enter a DBMS quiz topic.")
    else:
        try:
            backend.create_quiz(topic=quiz_topic)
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
