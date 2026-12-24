import requests
try:
    url = "https://jsonplaceholder.typicode.com/users/1"
    request = requests.get(url,timeout=10)
    request.raise_for_status()
    user =request.json()
    print(request.status_code)
    print("Student Name : ",user["name"])
    print("Student Email : ",user["email"])
except requests.exceptions.Timeout:
    print("Request timed out")