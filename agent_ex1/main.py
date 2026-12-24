import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# 1. Load credentials
load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

MODEL = "openai/gpt-oss-20b"


# 2. Define Python tool
def multiply(a, b):
    return a * b


# 3. Tool registry
tool_registry = {
    "multiply": multiply
}


# 4. Tool definition
tools = [
    {
        "type": "function",
        "name": "multiply",
        "description": "Multiply two numbers",
        "parameters": {
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"}
            },
            "required": ["a", "b"],
            "additionalProperties": False
        },
        "strict": True
    }
]


# 5. Get user request
user_input = input("You: ")
messages = [{"role": "user", "content": user_input}] 

# 6. Send request to Groq
response = client.responses.create(
    model = MODEL,
    input = messages,
    tools = tools
)
messages.extend(response.output)

tool_output = []

for item in response.output:
    print(item)
    if item.type == "function_call":
        tool_name = item.name
        arguments = json.loads(item.arguments)
        try:
            if tool_name not in tool_registry:
                raise ValueError("Tool not available")
            tool = tool_registry[tool_name]
            result = tool(**arguments)
            tool_result = str(result)
        except Exception as e:
            tool_result = f"Tool execution failed : {e}"

        tool_output.append({
            "type" : "function_call_output",
            "call_id": item.call_id,
            "output" : tool_result
        })

if tool_output:
    messages.extend(tool_output)
    final_response =client.responses.create(
        model = MODEL,
        tools = tools,
        input = messages
    )

    print("Agent:",final_response.output_text)
else :
    print("Agent:",response.output_text)