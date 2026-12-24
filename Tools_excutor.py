def calculator(a, b):
    return a + b


def multiply(a, b):
    return a * b


def student_info(name):
    return f"Student {name} is registered"

tools = {
    "calculator": calculator,
    "multiply": multiply,
    "student_info": student_info
}

def execute_tool(tool_name, arguments):

    if tool_name not in tools:
        raise ValueError("Tool not found")

    tool_function = tools[tool_name]

    result = tool_function(**arguments)

    return result
print(execute_tool("calculator", {"a": 50, "b": 30}))

print(execute_tool("multiply", {"a": 10, "b": 20}))

print(execute_tool("student_info", {"name": "Alice"}))