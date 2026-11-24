
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE = "http://developerschool.sch.id"
URL = BASE + "/login?dst=http%3A%2F%2Fneverssl.com%2F"

session = requests.Session()
response = session.get(URL, timeout=15)
soup = BeautifulSoup(response.text, "html.parser")

print("=== FORM ATTRIBUTES ===")

for form in soup.find_all("form"):
    print({
        "action": urljoin(response.url, form.get("action", "")),
        "method": form.get("method"),
        "id": form.get("id"),
        "name": form.get("name"),
        "onsubmit": form.get("onsubmit"),
    })

print("\n=== INLINE JAVASCRIPT ===")

for script in soup.find_all("script"):
    if script.string:
        content = script.string.strip()
        if content:
            print(content[:5000])

print("\n=== LOGIN SCRIPT ===")

for path in ["/md5.js", "/js/init.js"]:
    r = session.get(BASE + path, timeout=15)
    print(f"\n--- {path} ({r.status_code}) ---")
    print(r.text[:7000])
