def subtract(a,b):
    return a-b;

def add(a,b):
    return a+b

def multiply(a,b):
    return a*b

def divide(a,b):
    if b==0:
        raise ValueError("Cannot divide by zero")
    return a/b

tool_register ={
    "add":add,
    "subtract": subtract,
    "multiply":multiply,
    "divide":divide
}

def execute_tool(tool_name,arguments):
    if tool_name not in tool_register:
        raise ValueError("Tool not avaiable")

    tool = tool_register[tool_name]
    return tool(**arguments)

llm_response={                                  # llm simulation
    "tool_name": "add",
    "arguments":{
        "a":100,
        "b":0
        }
}
try:
    tool_name = llm_response["tool_name"]
    arguments =llm_response["arguments"]
    result = execute_tool(tool_name , arguments)
    print("Final Rsult : ",result)
except Exception as e:
    print("Excution error : ",e)