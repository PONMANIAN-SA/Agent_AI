import os
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client =OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

MODEL = "qwen/qwen3.8-27b"

def get_laptop_price (product):
    laptop_details = {
        "dell inspiron 15": 55000,
        "hp pavilion 15": 60000,
        "lenovo ideapad slim 5": 65000
    }
    price = laptop_details.get(product.lower())
    if price is None:
        raise ValueError("Laptop not found in detail list")
    return{
        "product" : product,
        "price" : price,
        "currency" : "INR"
    }

def calculate_discount(price,discount_percent):
    discount_amount = price*discount_percent / 100
    final_price = price -discount_amount
    return{
        "original_price" : price,
        "discount_percent" : discount_percent,
        "discount_amount" : discount_amount,
        "final_price" : final_price
    }

def convert_currency(amount, exchange_rate):
    converted_amount = amount * exchange_rate

    return {
        "original_amount": amount,
        "converted_amount": round(converted_amount, 2),
        "currency": "USD"
    }

tool_registry = {
    "get_laptop_price": get_laptop_price,
    "calculate_discount": calculate_discount,
    "convert_currency": convert_currency
}

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_laptop_price",
            "description": "Find the price of a laptop",
            "parameters": {
                "type": "object",
                "properties": {
                    "product": {"type": "string"}
                },
                "required": ["product"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_discount",
            "description": "Calculate discount and final price",
            "parameters": {
                "type": "object",
                "properties": {
                    "price": {"type": "number"},
                    "discount_percent": {"type": "number"}
                },
                "required": ["price", "discount_percent"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "convert_currency",
            "description": "Convert an amount from INR to USD using the supplied exchange rate",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number"},
                    "exchange_rate": {"type": "number"}
                },
                "required": ["amount", "exchange_rate"],
                "additionalProperties": False
            }
        }
    }
]

def execute_tool(tool_calls):
    results =[]
    for tool_call in tool_calls:
        name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        print(f"\nExecuting tool: {name}")
        print("Arguments:", arguments)
        try:
            function = tool_registry[name]
            result = function(**arguments)
        except Exception as e:
            result = {"error": str(e)}
        results.append({
            "role" : "tool",
            "tool_call_id" : tool_call.id,
            "content" : json.dumps(result)
        })
    return results

user_request = input("Enter your request: ")

messages = [
    {
        "role": "system",
        "content": """
        You are an intelligent tool-using agent.

        Follow these instructions:
        1. Use tools to complete calculations.
        2. First obtain the laptop price before calculating its discount.
        3. Use the discounted price for currency conversion.
        4. For this demonstration, use exchange rate 0.012
           when the user requests INR to USD conversion.
        5. After receiving each tool result, decide whether
           another tool is required.
        6. Never invent tool results.
        7. If a tool fails, explain the failure.
        8. Give the final answer when the task is complete.
        """
    },
    {
        "role": "user",
        "content": user_request
    }
]

MAX_ITERATIONS = 10

for iteration in range(MAX_ITERATIONS):

    print(f"\n========== ITERATION {iteration + 1} ==========")

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=tools,
        tool_choice="auto",
        parallel_tool_calls=False
    )
    message = response.choices[0].message
    messages.append(message)

    if not message.tool_calls:
        print("\nFINAL ANSWER:")
        print(message.content)
        break

    tool_results = execute_tool(message.tool_calls)

    messages.extend(tool_results)

else:
    print("\nMaximum iterations reached.")
    print("Agent stopped to prevent an infinite loop.")