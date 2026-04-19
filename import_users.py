import csv
import requests
import os

GRAPH = "https://graph.microsoft.com/v1.0"

def get_token(tenant, client_id, secret):
    url = f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token"
    data = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": secret,
        "scope": "https://graph.microsoft.com/.default",
    }
    r = requests.post(url, data=data)
    r.raise_for_status()
    return r.json()["access_token"]

def main():
    token = get_token(
        os.environ["DST_TENANT_ID"],
        os.environ["DST_CLIENT_ID"],
        os.environ["DST_CLIENT_SECRET"],
    )

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    with open("users.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            upn = row.get("UserPrincipalName")
            if not upn:
                continue

            body = {
                "accountEnabled": True,
                "displayName": upn,
                "mailNickname": upn.split("@")[0],
                "userPrincipalName": upn,
                "passwordProfile": {
                    "forceChangePasswordNextSignIn": True,
                    "password": "TempP@ssw0rd123!",
                },
            }

            r = requests.post(f"{GRAPH}/users", headers=headers, json=body)
            if r.status_code == 201:
                print("CREATED:", upn)
            elif r.status_code == 409:
                print("EXISTS:", upn)
            else:
                print("FAILED:", upn, r.status_code, r.text)

if __name__ == "__main__":
    main()
