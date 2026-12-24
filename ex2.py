import requests
try:
    url ="https://jsonplaceholder.typicode.com/posts"
    data= {
        "title": "Python API",
        "body": "Learning Agentic AI",
        "userId": 1
    }
    response =requests.post(url,json=data,timeout=10)
    response.raise_for_status()
    print(response.status_code)
    print(response.json())
except requests.exceptions.Timeout:
    print("Response time limit")