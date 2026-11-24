
import keyring
from getpass import getpass

SERVICE = "AutoWiFi-DeveloperSchool"

username = input("Username: ").strip()
password = getpass("Password: ")

if not username or not password:
    raise SystemExit("Username/password tidak boleh kosong.")

keyring.set_password(SERVICE, username, password)

print("Credentials saved to system keyring.")
