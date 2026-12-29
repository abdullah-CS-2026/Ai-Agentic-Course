
import os
import json
from pathlib import Path

import pymupdf
from fastapi import FastAPI
from dotenv import load_dotenv
from groq import Groq
from docx import Document
from pydantic import BaseModel


app = FastAPI()

# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("GROQ_API_KEY is missing from .env file")

client = Groq(api_key=API_KEY)

MODEL = "openai/gpt-oss-20b"


# ==========================================
# 2. PYDANTIC SCHEMAS
# ==========================================

class ChatRequest(BaseModel):
    question: str


# ==========================================
# 3. RESUME TEXT EXTRACTION
# ==========================================

def extract_resume_text(file_path: Path):

    if not file_path.exists():
        raise FileNotFoundError(
            f"Resume file not found: {file_path}"
        )

    extension = file_path.suffix.lower()
    text = ""

    # PDF extraction
    if extension == ".pdf":

        with pymupdf.open(file_path) as pdf:
            for page in pdf:
                text += page.get_text() + "\n"

    # DOCX extraction
    elif extension == ".docx":

        document = Document(file_path)

        for paragraph in document.paragraphs:
            text += paragraph.text + "\n"

        for table in document.tables:
            for row in table.rows:
                text += " | ".join(
                    cell.text for cell in row.cells
                ) + "\n"

    else:
        raise ValueError(
            "Only PDF and DOCX files are supported."
        )

    if not text.strip():
        raise ValueError(
            "No readable text found in the resume."
        )

    return text


# ==========================================
# 4. RESUME PARSING
# ==========================================

def resume_parser(resume_text: str):

    print("\n====================================")
    print("       RESUME PARSING STARTED")
    print("====================================")

    prompt = f"""
    You are an expert resume parser.

    Analyze the following resume and extract all relevant information.

    Return the response strictly in valid JSON format.

    JSON Structure:
    {{
        "personal_information": {{
            "name": "",
            "email": "",
            "phone": "",
            "location": "",
            "linkedin": "",
            "github": "",
            "portfolio": ""
        }},
        "professional_summary": "",
        "education": [
            {{
                "degree": "",
                "institution": "",
                "start_date": "",
                "end_date": ""
            }}
        ],
        "work_experience": [
            {{
                "job_title": "",
                "company": "",
                "location": "",
                "start_date": "",
                "end_date": "",
                "responsibilities": []
            }}
        ],
        "technical_skills": {{
            "programming_languages": [],
            "frameworks": [],
            "databases": [],
            "tools": [],
            "other_skills": []
        }},
        "projects": [
            {{
                "project_name": "",
                "description": "",
                "technologies": []
            }}
        ],
        "certifications": [],
        "achievements": []
    }}

    Instructions:
    1. Extract only information present in the resume.
    2. Do not invent missing information.
    3. Use empty strings for missing text fields.
    4. Use empty arrays for missing list fields.
    5. Return valid JSON only. Do not include Markdown code blocks.

    Resume:
    {resume_text}
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={
            "type": "json_object"
        },
        temperature=0
    )

    resume_json = json.loads(
        response.choices[0].message.content
    )

    print("\nResume Parsed Successfully.")

    return resume_json


# ==========================================
# 5. ASK QUESTION
# ==========================================

def ask_question(question: str, resume_data: dict):

    system_prompt = f"""
    You are an expert career advisor.

    Based on the following resume data, answer the question below.

    Resume Data:
    {json.dumps(resume_data, indent=4)}

    Instructions:
    1. Provide a concise and informative answer.
    2. If the information is not available in the resume data,
       respond with "Information not available in the resume."
    3. Do not provide any additional information or context.
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": question
            }
        ],
        temperature=0
    )

    answer = response.choices[0].message.content

    print("\nQuestion Answered Successfully.")

    return answer


# ==========================================
# 6. API ENDPOINTS
# ==========================================

@app.get("/")
def home():

    resume_text = extract_resume_text(
        Path("my_resume.pdf")
    )

    resume_data = resume_parser(resume_text)

    print(json.dumps(resume_data, indent=4))

    return {"message": "AI Agent is running!"}


@app.post("/chat")
def chat(request: ChatRequest):

    resume_text = extract_resume_text(
        Path("my_resume.pdf")
    )

    resume_data = resume_parser(resume_text)

    answer = ask_question(
        request.question,
        resume_data
    )

    return {"answer": answer}
