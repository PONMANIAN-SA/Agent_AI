import os
import json
import requests
from openai import OpenAI
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor,as_completed

load_dotenv()

client = OpenAI(
    api_key= os.getenv("GROQ_API_KEY"),
    base_url= "https://api.groq.com/openai/v1"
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

def get_weather(location):
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    geo_response = requests.get(
        geo_url,
        params= {"name" : location,"count" : 1},
        timeout=10
    )
    geo_response.raise_for_status()
    geo_data = geo_response.json()
    if not geo_data.get("results"):
        raise ValueError("Location not found")
    place = geo_data["results"][0]

    weather_url = "https://api.open-meteo.com/v1/forecast"
    weather_response = requests.get(
        weather_url,
        params={"latitude" : place["latitude"],
                "longitude" : place["longitude"],
                "current" :"temperature_2m,relative_humidity_2m"
                },
                timeout=10
    )
    weather_response.raise_for_status()
    weather = weather_response.json()["current"]
    return{
        "location" : location,
        "temperatue" : weather["temperature_2m"],
        "humidity" : weather["relative_humidity_2m"]
    }
def calculate_discount(price,discount_percent):
    discount_amount = price*discount_percent / 100
    final_price = price -discount_amount
    return{
        "original_price" : price,
        "discount_percent" : discount_percent,
        "discount_amount " : discount_amount,
        "final_price " : final_price
    }
tool_registry = {
    "get_laptop_price" : get_laptop_price,
    "get_weather" : get_weather,
    "calculate_discount" : calculate_discount
}

independent_tools =[
    {
        "type" : "function",
        "function" : {
            "name" : "get_laptop_price",
            "description" : "get the price of the laptop from details",
            "parameters" : {
                "type" : "object",
                "properties" :{
                    "product" : {"type" :"string"}
                },
                "required" : ["product"]
            }
        } 
    },
    {
        "type" : "function",
        "function" : {
            "name" : "get_weather",
            "description" : "get the current weather for city",
            "parameters" : {
                "type" : "object",
                "properties" :{
                    "location" : {"type" :"string"}
                },
                "required" : ["location"]
            }
        } 
    }
]

dependent_tools =[
    {
        "type" : "function",
        "function" : {
            "name" : "calculate_discount",
            "description" : "get the price of the laptop from details",
            "parameters" : {
                "type" : "object",
                "properties" :{
                    "price" : {"type" :"number"},
                    "discount_percent" : {"type" : "number"}
                },
                "required" : ["price","discount_percent"]
            }
        } 
    }
]

def execute_parallel (tool_calls):
    results =[]
    with ThreadPoolExecutor(max_workers=2) as executor:
        future_map = {}
        for tool_call in tool_calls:
            name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)
            function = tool_registry[name]
            future = executor.submit(function,**arguments)
            future_map[future] = tool_call

        for future in as_completed(future_map):
            tool_call = future_map[future]
            try:
                result = future.result()
            except Exception as e:
                result = {"error":str(e)}
            results.append({
                "role" : "tool",
                "tool_call_id" : tool_call.id,
                "name" : tool_call.function.name,
                "content" : json.dumps(result)
                })
    return results

user_request = input("Enter laptop prize and city to check weather : ")

messages = [
    {
        "role": "system",
        "content": """
        You are an agent that uses tools.

        First, identify the independent tool calls.
        Do not calculate the discount yourself.
        Use the provided tools.
        """
    },
    {
        "role": "user",
        "content": user_request
    }
]

response = client.chat.completions.create(
    model= MODEL,
    messages= messages,
    tools= independent_tools,
    tool_choice= "auto",
    parallel_tool_calls= True
)
message = response.choices[0].message
messages.append(message)
print(message)
if message.tool_calls:
    print("\n Inpendent tools request")
    for call in message.tool_calls:
        print(call.function.name)

    tool_result = execute_parallel(message.tool_calls)
    messages.extend(tool_result)

    response = client.chat.completions.create(
        model= MODEL,
        messages =messages,
        tools =dependent_tools,
        tool_choice = "auto"
    )
    message = response.choices[0].message
    messages.append(message)
    if message.tool_calls:
        for call in message.tool_calls:
            name = call.function.name
            arguments = json.loads(call.function.arguments)
            result = tool_registry[name](**arguments)
            messages.append({
                "role" : "tool",
                "tool_call_id" : call.id,
                "name" : name,
                "content" : json.dumps(result)
            })
    final_response = client.chat.completions.create(
        messages=messages,
        model=MODEL
    )
    print("\nFINAL ANSWER:")
    print(final_response.choices[0].message.content)

else:
    print(message.content)