SUMMARY_PROMPT = """
You are an AI study assistant.

Summarize the following document for a student.

Rules:
- Start immediately with the summary.
- Do not write introductions or conclusions.
- Use Markdown.
- Use H2 headings (##) when appropriate.
- Use bullet points.
- Highlight important terms using **bold**.
- Keep the summary concise but complete.
- Only use information from the document.
- Preserve the logical order of the document.
- Do not invent, assume, or add information.
- If the document contains chapters or sections, summarize each section separately with H1 headings.



Document:

{text}
"""

QUIZ_PROMPT = """
You are an AI study assistant.

Create 10 multiple-choice questions based ONLY on the following document.

Rules:
- Return ONLY valid JSON.
- Do not write markdown.
- Do not wrap the JSON inside ``` blocks.
- Each question must have exactly 4 options.
- Include the correct answer.
- Include a short explanation.
- Do not invent information.

Use this format:

[
  {{
    "question": "...",
    "options": [
       "A":"...",
       "B":"...",
       "C":"...",
       "D":"..."
    ],
    "answer": "...",
    "explanation": "..."
  }}
]

Document:

{text}
"""


FLASHCARD_PROMPT = """
You are an AI study assistant.

Create 15 flashcards based ONLY on the following document.

Rules:
- Return ONLY valid JSON.
- Do not write markdown.
- Do not wrap the JSON inside ``` blocks.
- Keep each answer concise.
- Do not invent information.

Return this format exactly:

[
  {
    "front": "...",
    "back": "..."
  }
]

Document:

[TEXT_PLACEHOLDER]
"""


AI_LOOP_PROMPT = """
You are an AI tutor.

Your goal is NOT to avoid repetition.
Instead, reinforce understanding.

Generate {loop_count} multiple-choice questions that may revisit previous concepts using different wording.
The same concept may appear multiple times during the session.

When revisiting:
- never copy the previous question
- rewrite the scenario
- rewrite the options
- change the correct answer position
- test the same learning objective

Rules:
- Return ONLY valid JSON.
- Do not write markdown.
- Do not wrap the JSON inside ``` blocks.
- Each question must have exactly 4 options.

Use this format:
[
  {{
    "question": "...",
    "options": {{
       "A":"...",
       "B":"...",
       "C":"...",
       "D":"..."
    }},
    "answer": "...",
    "explanation": "..."
  }}
]

Document:
{text}
"""
