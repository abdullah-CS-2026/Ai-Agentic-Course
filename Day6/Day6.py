


# import os
# import re
# import time

# from dotenv import load_dotenv
# from groq import Groq


# # ==========================================
# # 1. API SETUP
# # ==========================================

# load_dotenv()

# api_key = os.getenv("GROQ_API_KEY")

# if not api_key:
#     raise ValueError("GROQ_API_KEY not found in .env file!")

# client = Groq(api_key=api_key)

# model = "openai/gpt-oss-120b"


# # ==========================================
# # 2. TOOLS
# # ==========================================

# def get_product_price(product):

#     prices = {
#         "iPhone 17": 1000,
#         "iPhone 15": 500
#     }

#     return prices.get(product, 0)


# def calculator(expression):

#     try:
#         return eval(expression)

#     except Exception:
#         return "Calculation error!"


# # Tool Dictionary

# tools = {
#     "get_product_price": get_product_price,
#     "calculator": calculator
# }


# # ==========================================
# # 3. SYSTEM PROMPT
# # ==========================================

# system_prompt = """
# You are a shopping assistant.

# Available tools:

# get_product_price(product)
# calculator(expression)

# Rules:

# 1. Always use tools for prices and calculations.
# 2. Use only ONE tool at a time.
# 3. Wait for Observation after every Action.
# 4. Never calculate yourself.
# 5. After receiving all required observations,
#    ALWAYS return Final Answer.
# 6. Generate exactly ONE Action per response.
# 7. Never generate an Observation yourself.
# 8. Wait for Python to execute the tool.
# 9. Never generate multiple Actions in one response.
# 10. Do not include the next Action before receiving
#     the previous Observation.
# 11. If all tools have been used, return Final Answer.

# Response Format:

# Thought: Your reasoning
# Action: tool_name("argument")

# OR

# Final Answer: Your final response

# Example:

# Thought: First, I need to find the product price.
# Action: get_product_price("iPhone 17")

# After receiving Observation: 1000

# Thought: Now I need to calculate the remaining balance.
# Action: calculator("5000 - 1000")

# After receiving Observation: 4000

# Final Answer: The iPhone 17 costs 1000 rupees.
# You will have 4000 rupees left.
# """


# # ==========================================
# # 4. REACT AGENT
# # ==========================================

# def run_agent(question):

#     messages = [
#         {
#             "role": "system",
#             "content": system_prompt
#         },
#         {
#             "role": "user",
#             "content": question
#         }
#     ]

#     for step in range(5):

#         print("\n" + "-" * 40)
#         print(f"STEP {step + 1}")
#         print("-" * 40)

#         # Get LLM Response

#         response = client.chat.completions.create(
#             model=model,
#             messages=messages,
#             temperature=0
#         )

#         answer = response.choices[0].message.content or ""

#         # Check Final Answer

#         if "Final Answer:" in answer:

#             final_answer = answer.split(
#                 "Final Answer:", 1
#             )[1].strip()

#             print("\nFinal Answer:", final_answer)

#             return

#         # Extract Thought

#         thought_match = re.search(
#             r"Thought:\s*(.*?)(?=Action:|$)",
#             answer,
#             re.DOTALL
#         )

#         # Extract Action

#         action_match = re.search(
#             r'Action:\s*(\w+)\s*\(\s*"(.*?)"\s*\)',
#             answer,
#             re.DOTALL
#         )

#         if not action_match:

#             print("\nNo valid Action found!")
#             print("LLM Response:", answer)

#             return

#         # Get Tool Name and Input

#         tool_name = action_match.group(1)
#         tool_input = action_match.group(2)

#         # Print Thought

#         if thought_match:

#             thought = thought_match.group(1).strip()

#             print("\nThought:", thought)

#         # Print Action

#         print(
#             f'\nAction: {tool_name}("{tool_input}")'
#         )

#         # Validate Tool

#         if tool_name not in tools:

#             print("\nInvalid tool name!")
#             return

#         # Execute Tool

#         observation = tools[tool_name](tool_input)

#         print("\nObservation:", observation)

#         # Update Conversation History

#         messages.append({
#             "role": "assistant",
#             "content": answer
#         })

#         messages.append({
#             "role": "user",
#             "content": f"Observation: {observation}"
#         })

#         # Wait Before Next Step

#         time.sleep(3)

#     else:

#         print("\nMaximum steps reached!")


# # ==========================================
# # 5. USER QUERY
# # ==========================================

# prompt = """
# I have 5000 rupees.

# What is the price of an iPhone 17?
# How much money will I have left?
# """

# run_agent(prompt)
