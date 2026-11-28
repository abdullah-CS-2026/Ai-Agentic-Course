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

prompt1="Hi"

prompt2="Explain time travel in Detail but under 100 words"

prompt3="Write a 1000 word essay on the impact of climate change on global agriculture"

prompts =[prompt1,prompt2,prompt3]


for prompt in prompts:
    message={
        "role":role,
        "content":prompt
    }

    messages=[message]
    # Added Tokens
    response=client.chat.completions.create(model=model,messages=messages, max_tokens=50)
    print(response.choices[0].message.content)
    print(f"Prompt:{prompt} --> Your token: {response.usage.prompt_tokens} completeion_tokens: {response.usage.completion_tokens} Total Tokens: {response.usage.total_tokens}  Finish_Reason {response.choices[0].finish_reason}")

