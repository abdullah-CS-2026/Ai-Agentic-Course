import os
from dotenv import load_dotenv
from pathlib import Path
from groq import  Groq

from pydantic import BaseModel
class Ticket(BaseModel):
    name: str
    age: int
    city: str
    country: str
    degree: str
    university: str
    occupation: str
    skills: list[str]
    hobbies: list[str]

schema = Ticket.model_json_schema()

response_format ={
    "type": "json_object",
}

system_prompt=f"""
Extract the personal information from the Ticket strictly based on this schema and give a json output: {schema}
"""

message_system={
    "role":"system",
    "content":system_prompt
}



load_dotenv()
main_api_key=os.getenv("GROQ_API_KEY")
 
if not main_api_key:
    raise ValueError("GROQ_API_KEY environment variable is not set. Please set it in your .env file.")

client=Groq(api_key=main_api_key)
model = "openai/gpt-oss-20b"


text="My name is Ali Ahmed. I am 24 years old and I live in Lahore, Pakistan. I have completed my Bachelor's degree in Computer Science from the University of Punjab. I am currently working as a Software Developer. I have skills in Python, JavaScript, React.js, Node.js, and MongoDB. In my free time, I enjoy reading books, playing cricket, and learning new technologies."

prompt = f"""
This is a customer ticket. Please extract the personal information from this.
{text}
"""

message={
        "role":"user",
        "content":prompt
    }
messages=[message, message_system]

    # Added Tokens
response=client.chat.completions.create(model=model,messages=messages, temperature=2)

answer = response.choices[0].message.content
print(answer)

