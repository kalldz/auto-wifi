
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

URL = (
    "http://developerschool.sch.id/login"
    "?dst=http%3A%2F%2Fneverssl.com%2F"
)

session = requests.Session()

try:
    r = session.get(URL, timeout=15)

    print("Status:", r.status_code)
    print("Final URL:", r.url)
    print("Cookies:", list(session.cookies.keys()))

    soup = BeautifulSoup(r.text, "html.parser")

    print("\n=== LOGIN FORMS ===")

    for form in soup.find_all("form"):
        print("\nAction:", urljoin(r.url, form.get("action", "")))
        print("Method:", form.get("method", "GET"))
        print("Encoding:", form.get("enctype"))

        for field in form.find_all(["input", "button"]):
            print({
                "tag": field.name,
                "name": field.get("name"),
                "type": field.get("type"),
                "id": field.get("id"),
            })

    print("\n=== SCRIPTS ===")

    for script in soup.find_all("script", src=True):
        print(urljoin(r.url, script["src"]))

except requests.RequestException as e:
    print("Error:", e)
