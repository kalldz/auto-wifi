
import time
import logging
from pathlib import Path
from urllib.parse import urljoin

import requests
import keyring

from auth import login


SERVICE = "AutoWiFi-DeveloperSchool"
USERNAME = keyring.get_credential(SERVICE, None)

if USERNAME is None:
    raise SystemExit("Credentials not configured.")

USERNAME = USERNAME.username
PASSWORD = keyring.get_password(SERVICE, USERNAME)

if not PASSWORD:
    raise SystemExit("Password not found in Windows Credential Manager.")

PROBE_URL = "http://neverssl.com/"
PORTAL_HOST = "developerschool.sch.id"

Path("logs").mkdir(exist_ok=True)

logging.basicConfig(
    filename="logs/wifi.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)


def check_connection(session):
    probe_url = "http://www.msftconnecttest.com/connecttest.txt"

    try:
        response = session.get(
            probe_url,
            timeout=10,
            allow_redirects=False
        )

        location = response.headers.get("Location", "")

        if PORTAL_HOST in location:
            return False, urljoin(probe_url, location)

        if (
            response.status_code == 200
            and response.text.strip() == "Microsoft Connect Test"
        ):
            return True, None

        logging.warning(
            "Unexpected connectivity response: HTTP %s, body=%r",
            response.status_code,
            response.text[:150]
        )
        return False, None

    except requests.RequestException as error:
        logging.warning("Connectivity check failed: %s", error)
        return False, None


def main():

    logging.info("AutoWiFi started")

    session = requests.Session()

    while True:

        connected, portal_url = check_connection(session)

        if connected:
            time.sleep(30)
            continue

        if portal_url:

            logging.info("Captive portal detected")

            try:
                result = login(
                    session,
                    portal_url,
                    USERNAME,
                    PASSWORD
                )

                logging.info(
                    "Login POST returned HTTP %s",
                    result.status_code
                )

                time.sleep(3)

                verified, _ = check_connection(session)

                if verified:
                    logging.info("Authentication successful")
                else:
                    logging.warning(
                        "Authentication not confirmed"
                    )

            except Exception as error:
                logging.exception("Authentication failed: %s", error)

        time.sleep(30)


if __name__ == "__main__":
    main()
