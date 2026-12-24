import requests
url = "https://jsonplaceholder.typicode.com/posts" //public API endpoint for creating a new post
data = {
    "title": "Agentic AI",
    "body": "Learning API handling",
    "userId": 1
}
response = requests.post(url, json=data)
print(response.status_code)
print(response.json())