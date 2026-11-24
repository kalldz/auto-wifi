
import re
import hashlib
import requests

from bs4 import BeautifulSoup
from urllib.parse import urljoin


SERVICE_URL = "http://developerschool.sch.id/login"


def decode_js_octal(value):
    """Decode JavaScript octal escape sequences."""

    value = re.sub(
        r"\\([0-7]{1,3})",
        lambda m: chr(int(m.group(1), 8)),
        value
    )

    return value.encode("latin-1")


def calculate_chap(prefix, challenge, password):
    chap_id = decode_js_octal(prefix)
    challenge_bytes = decode_js_octal(challenge)

    if len(chap_id) != 1:
        raise ValueError("Unexpected CHAP ID")

    if len(challenge_bytes) != 16:
        raise ValueError("Unexpected CHAP challenge length")

    password_bytes = password.encode("utf-8")

    payload = chap_id + password_bytes + challenge_bytes

    return hashlib.md5(payload).hexdigest()


def login(session, portal_url, username, password):

    response = session.get(
        portal_url,
        timeout=15
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    sendin = soup.find("form", attrs={"name": "sendin"})
    login_form = soup.find("form", attrs={"name": "login"})

    if not sendin or not login_form:
        raise RuntimeError("Login forms not found")

    inline_scripts = "\n".join(
        script.string or script.get_text()
        for script in soup.find_all("script")
    )

    pattern = (
        r"hexMD5\(\s*"
        r"'((?:\\[0-7]{1,3}|[^'])*)'"
        r"\s*\+\s*document\.login\.password\.value"
        r"\s*\+\s*"
        r"'((?:\\[0-7]{1,3}|[^'])*)'"
    )

    match = re.search(pattern, inline_scripts)

    if not match:
        raise RuntimeError("MikroTik CHAP parameters not found")

    chap_prefix, challenge = match.groups()

    hashed_password = calculate_chap(
        chap_prefix,
        challenge,
        password
    )

    data = {}

    for field in sendin.find_all("input"):
        name = field.get("name")

        if name:
            data[name] = field.get("value", "")

    data["username"] = username
    data["password"] = hashed_password

    action = urljoin(
        response.url,
        sendin.get("action", "/login")
    )

    result = session.post(
        action,
        data=data,
        timeout=15,
        allow_redirects=True
    )

    print("\n=== LOGIN DEBUG ===")
    print("HTTP status:", result.status_code)
    print("Final URL:", result.url)

    print("Redirect history:")
    for item in result.history:
        print(
            item.status_code,
            item.url,
            "->",
            item.headers.get("Location")
        )

    soup_result = BeautifulSoup(result.text, "html.parser")
    page_text = soup_result.get_text(" ", strip=True)

    print("Page title:", soup_result.title.get_text(strip=True)
          if soup_result.title else "(no title)")
    print("Response excerpt:", page_text[:500])
    print("Cookies:", session.cookies.get_dict())
    print("===================\n")

    return result
