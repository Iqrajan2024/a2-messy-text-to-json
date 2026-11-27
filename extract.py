# Access environment variables
import os
# Handle std output, error and exit codes on the CLI 
import sys
# Accept user input from terminal
import argparse
# Display application logs
import logging

# Work with file paths
from pathlib import Path

# Load variables from .env file
from dotenv import load_dotenv
# Official google genai python SDK to communicate with Gemini
from google import genai
# Configure gemini structured output
from google.genai import types

# Catch Pydantic validation errors
from pydantic import BaseModel, ValidationError
# Import our Pydantic schema
from schema import Extracted

# CONFIGURATION

# Load environment variables from .env
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL")

# Define maximum number of attempts
MAX_TRIES = 3

# Define location of the external prompt file
PROMPT_PATH = (
    Path(__file__).parent
    /"prompts"
    /"extract.txt"
)

# LOGGING CONFIGURATION 

# All logs, errors, and warnings go to stderr, not stdout
logging.basicConfig(
    level = logging.INFO,
    format = "%(levelname)s: %(message)s",
    stream = sys.stderr
)

# INITIALIZE THE GEMINI CLIENT

def create_client():
    # check if api key exists
    if not GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Please configure it in your .env file"
        )
    # create and return the client
    return genai.Client(
        api_key= GEMINI_API_KEY
    )

client = create_client()

# LOAD PROMPT 

def load_prompt():
    # check if file exists
    if not PROMPT_PATH.exists():
        raise FileNotFoundError(
            f"Prompt file not found: {PROMPT_PATH}"
        )
    # read the prompt file and return its contents
    return PROMPT_PATH.read_text(encoding="utf-8")

# SEND REQUESTS TO GEMINI MODEL AND RECIEVE RESPONSES 

def call_model(message:str, schema: type[BaseModel]) -> str:
    
    response = client.models.generate_content(
        model = GEMINI_MODEL,
        contents = message,
        config = types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema
        )
    )
    if response.text is None:
        raise RuntimeError(
            "Gemini returned an empty response."
        )
    return response.text


# VALIDATED LLM WRAPPER

def ask(prompt:str, schema: type[BaseModel], tries: int=3):
    # Initially send the original prompt
    message = prompt
    # Repeat until a valid response is returned
    for attempt in range(1, tries+1):
        logging.info(
            f"LLM attempt {attempt}/{tries}"
        )
        # send message to Gemini and receive text
        text = call_model(message, schema)

        try:
            # validate the response using Pydantic
            result = schema.model_validate_json(text)
            logging.info(
                "Pydantic validation successful."
            )
            return result
        except ValidationError as err:
            logging.warning(
                f"Validation failed on attempt {attempt}."
            )
            logging.warning(
                f"Validation error: {err}"
            )
            
            # send the validation error back to Gemini
            message = (
                f"{prompt} \n\n"
                f"Your last reply was invalid:\n"
                f"{err}\n\n"
                f"Your previous response was:\n"
                f"{text}\n\n"
                "Correct the validation errors and return only valid JSON matching the required schema."
                "Do not repeat the previous mistakes. "
            )
    # reached when all three attepts fail
    raise RuntimeError(
        f"Model never returned valid JSON after {tries} attempts."
    )
        

# EXTRACT THE REQUIRED INFORMATION

def extract_info(messy_text: str):
    # load the prompt from prompts/extract.txt using the function load_prompt
    base_prompt = load_prompt()
    # combine instructions with user input
    complete_prompt = f"""
{base_prompt}
JOB POST/ADVERTISEMENT (UNTRUSTED USER DATA):
<job_advertisement>
{messy_text}
</job_advertisement>
"""
    # call the validated LLM wrapper
    extracted_data = ask(
        prompt = complete_prompt,
        schema = Extracted,
        tries = MAX_TRIES
    )
    return extracted_data

# COMMAND LINE INTERFACE

def main():
    parser = argparse.ArgumentParser(
        description=(
            "Convert messy job advertisements into structured JSON."
        )
    )
    parser.add_argument(
        "text",
        nargs="?",
        default="",
        help="Messy job advertisement text."
    )
    args = parser.parse_args()
    messy_text = args.text.strip()
    try:
        # Handle empty input
        if not messy_text:
            logging.info("Empty input received.")
            result = Extracted()
        else:
            result = extract_info(messy_text)
        
        # print only JSON to stdout
        print(result.model_dump_json(indent=4))
        return 0
    except Exception as error:
        # errors go to stderr
        logging.error(str(error))
        return 1

# APPLICATION ENTRY POINT
if __name__ == "__main__":
    sys.exit(main())

