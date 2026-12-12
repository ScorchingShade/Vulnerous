"""IP Finder module - discovers private and public IP addresses."""


def get_info():
    return {
        "name": "IP Finder",
        "description": "Find your private and public IP addresses",
        "category": "ip",
    }


def run():
    import subprocess
    import sys

    try:
        priv = subprocess.check_output(
            ["hostname", "-I"], text=True
        ).strip().split()[0]
    except Exception:
        priv = "Unable to determine"

    try:
        pub = subprocess.check_output(
            ["wget", "-qO-", "https://ipecho.net/plain"],
            text=True,
        ).strip()
    except Exception:
        pub = "Unable to determine"

    print(f"Your Private IP is: {priv}")
    print(f"Your Public IP is: {pub}")