# Manual AI evaluation checklist

Use the exact inputs and expected behavior for TC-1 through TC-5 in
[SRS Section 11](../docs/SRS.md#11-test-plan). Do not maintain a second copy of
the prompts here.

## Run procedure

1. Configure the local Gemini settings in `.env`; do not print or share their
   values.
2. Run TC-1 through TC-4 through `backend.answer_question()`. Record the returned
   `source_refs`, not every passage that retrieval found.
3. Run TC-5 through `ai.ask_ai()` with the SRS prompt. Confirm one tool
   invocation, an attempt with exactly 10 four-option questions, and no answer
   key in the tool result.
4. Record actual output and pass/fail below. Use `Not run` when live Gemini
   settings or the required tool flow are unavailable; do not infer a pass from
   a mocked response.

| SRS case | Pass/fail or not run | Observed source labels | Notes |
|---|---|---|---|
| TC-1 | Not run | None observed | Live Gemini settings are unavailable. |
| TC-2 | Not run | None observed | Live Gemini settings are unavailable. |
| TC-3 | Not run | None observed | Live Gemini settings are unavailable. |
| TC-4 | Not run | None observed | Live Gemini settings are unavailable. |
| TC-5 | Not run | None observed | Live Gemini settings are unavailable. |

Local mocked checks verified retrieval handoff and source filtering; they do not
count as AI evaluation passes.
