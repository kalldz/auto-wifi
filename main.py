
import ctypes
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
MAX_LOGIN_ATTEMPTS = 4

Path("logs").mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("logs/wifi.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)


def show_status(message, warning=False):
    icon = 0x30 if warning else 0x40
    ctypes.windll.user32.MessageBoxW(None, message, "Auto WiFi", icon)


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

    logging.info("AutoWiFi aktif; memantau koneksi internet.")

    session = requests.Session()
    failure_notified = False

    while True:

        connected, portal_url = check_connection(session)

        if connected:
            time.sleep(30)
            continue

        if portal_url:

            logging.info("Portal Wi-Fi terdeteksi; mencoba login.")

            for attempt in range(1, MAX_LOGIN_ATTEMPTS + 1):
                logging.info(
                    "Percobaan login %s/%s.",
                    attempt,
                    MAX_LOGIN_ATTEMPTS
                )

                try:
                    result = login(
                        session,
                        portal_url,
                        USERNAME,
                        PASSWORD
                    )

                    logging.info(
                        "Permintaan login mendapat respons HTTP %s; memverifikasi akses internet.",
                        result.status_code
                    )

                    time.sleep(3)

                    verified, _ = check_connection(session)

                    if verified:
                        logging.info(
                            "Login berhasil; koneksi internet terverifikasi. Program akan berhenti."
                        )
                        show_status(
                            "Login Wi-Fi berhasil dan koneksi internet sudah aktif."
                        )
                        return

                    logging.warning(
                        "Login belum terverifikasi pada percobaan %s/%s.",
                        attempt,
                        MAX_LOGIN_ATTEMPTS
                    )

                except Exception:
                    logging.exception(
                        "Login gagal pada percobaan %s/%s.",
                        attempt,
                        MAX_LOGIN_ATTEMPTS
                    )

                if attempt < MAX_LOGIN_ATTEMPTS:
                    time.sleep(3)

            logging.error(
                "Login gagal setelah %s percobaan; pemantauan dilanjutkan.",
                MAX_LOGIN_ATTEMPTS
            )
            if not failure_notified:
                show_status(
                    "Login Wi-Fi gagal setelah 4 percobaan. "
                    "Pemantauan dilanjutkan; detailnya ada di logs\\wifi.log.",
                    warning=True
                )
                failure_notified = True

        time.sleep(30)


if __name__ == "__main__":
    main()
