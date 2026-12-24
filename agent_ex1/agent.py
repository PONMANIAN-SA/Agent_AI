import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor, as_completed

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

def add(a,b):
    return a+b

def execute_tool(item):
    tool_name = item.name
    arguments = json.loads(item.arguments)
    try:
        if tool_name not in tool_registry:
            raise ValueError("Tool not avaiable")
        tool = tool_registry[tool_name]
        result = tool(**arguments)
        tool_result = str(result)
        return {
            "type" : "function_call_output",
            "call_id" : item.call_id,
            "output" : tool_result
        }
    except Exception as e:
        return {
            "type" : "function_call_output",
            "call_id" : item.call_id,
            "output" : f"Tool execution failed {e}"
        }

# 3. Tool registry
tool_registry = {
    "multiply": multiply,
    "add" : add
}


# 4. Tool definition
tools = [
    {
        "type": "function",
        "name": "add",
        "description": "Add two numbers",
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
    },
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
while True:
    user_input = input("You: ")
    if user_input.lower() == "exit":
        break
    messages = [{"role": "user", "content": user_input}] 
    #  Inner loop: Agent execution
    while True:
        response = client.responses.create(
            model = MODEL,
            input = messages,
            tools = tools
        )
        messages.extend(response.output)

        tool_call =[
            item for item in response.output
            if item.type=="function_call"]
        
        if not tool_call: 
            print("Agent:",response.output_text)
            break;
        
        tool_output = []

        with ThreadPoolExecutor(max_workers=5) as executor:
            futures =[
                executor.submit(execute_tool,item)
                for item in tool_call
            ]

            for future in as_completed(futures):
                tool_output.append(future.result())

        messages.extend(tool_output)