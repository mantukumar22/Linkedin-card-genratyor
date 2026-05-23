import requests
import json

url = "http://127.0.0.1:8080/generate"
payload = {"profile_url": "https://www.linkedin.com/in/williamhgates"}
headers = {"Content-Type": "application/json"}

try:
    response = requests.post(url, data=json.dumps(payload), headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
