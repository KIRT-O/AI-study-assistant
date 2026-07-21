import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai.errors import ClientError
import json

# import our prompt template for summarization
from prompts import AI_LOOP_PROMPT, FLASHCARD_PROMPT, SUMMARY_PROMPT, QUIZ_PROMPT


load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def generate_summary(text):

    # use our SUMMARY_PROMPT template to create a prompt for the Gemini API
    prompt = SUMMARY_PROMPT.format(text=text)

    return ask_gemini(prompt)
    

# global function to send a prompt to Gemini and return the response
def ask_gemini(prompt):
    """
    Send a prompt to Gemini and return the response.
    """

    max_retries = 3

    # Simple defensive check if prompt itself is missing
    if not prompt:
        return "Error: Prompt context is empty."
    
    for attempt in range(max_retries):

        try:

            response = client.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=prompt
            )
            if response and response.text:
                return response.text
            
            return "Error: Gemini API returned an empty response."

        except ClientError as e:

            # Check if it's a Rate Limit error (429)
            # We handle it dynamically by looking at the status code or string content
            is_rate_limit = False
            if hasattr(e, 'code') and e.code == 429:
                is_rate_limit = True
            elif "429" in str(e) or "ResourceExhausted" in str(e):
                is_rate_limit = True

            if is_rate_limit:
                if attempt < max_retries - 1:
                    
                    # Wait and retry on next loop iteration
                    time.sleep(2 ** attempt)  # Exponential backoff: 2, 4, 8 seconds
                    continue
                else:
                    return "Error: API rate limit exceeded. Please wait a minute before refreshing again."
            
            # Print any other unexpected exception directly to the VS Code terminal for debugging
            print(f"Unexpected API Exception: {e}")
            return f"Error: Failed to communicate with AI model. Details: {e}"
            
    return "Error: Request failed after maximum retries."


def generate_quiz(text):

    prompt = QUIZ_PROMPT.format(text=text)

    response = ask_gemini(prompt)

    return json.loads(response)


def generate_flashcards(text):

    prompt = FLASHCARD_PROMPT.replace("[TEXT_PLACEHOLDER]", text)

    response = ask_gemini(prompt)

    return json.loads(response)


def generate_ai_loop(text, loop_count):
    # we send the text and the loop count to the prompt
    prompt = AI_LOOP_PROMPT.format(text=text, loop_count=loop_count)
    response = ask_gemini(prompt)
    return json.loads(response)