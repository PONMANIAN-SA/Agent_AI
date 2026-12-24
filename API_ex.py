import requests
url ="https://jsonplaceholder.typicode.com/posts"
headers = {
    "Authorization": "Bearer TEST_TOKEN",
    "Content-Type": "application/json"
}
try:
    response =requests.get(url,headers =headers,timeout=10)
    requests.raise_for_status
    print(response.stats_code())
except requests.exceptions.Timeout:
    print("Request timed out")