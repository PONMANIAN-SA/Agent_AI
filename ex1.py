import requests
try:
    request= requests.get("https://jsonplaceholder.typicode.com/users/1",timeout=10)
    request.raise_for_status()  # Raise an exception for HTTP errors
    
    print(request.status_code)
    user = request.json()
    print(user["name"])
    print(user["email"])

except requests.exceptions.Timeout:
    print("Request timed out")
except requests.exceptions.RequestException as e:
    print( "API error:", e)