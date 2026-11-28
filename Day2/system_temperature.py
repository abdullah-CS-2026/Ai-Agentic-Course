import os
from dotenv import load_dotenv
from pathlib import Path
from groq import  Groq

load_dotenv()
main_api_key=os.getenv("GROQ_API_KEY")

if not main_api_key:
    raise ValueError("GROQ_API_KEY environment variable is not set. Please set it in your .env file.")

client=Groq(api_key=main_api_key)
model = "openai/gpt-oss-20b"
role="user"
prompt="Suggesst a brand Name"

# System Role
message_system={
    "role": "system",
    "content": "You are brand manager who suggests name for my food company. My brand is related to bakery products. "
}

message={
    "role":role,
    "content":prompt
    }

messages=[message_system, message]

# Add temperature Role 

response=client.chat.completions.create(model=model,messages=messages, temperature=2)
print(response.choices[0].message.content)