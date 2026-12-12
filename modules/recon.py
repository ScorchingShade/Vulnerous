"""Reconnaissance module - network scanning and analysis."""


def get_info():
    return {
        "name": "Reconnaissance",
        "description": "Network scanning and reconnaissance tools",
        "category": "recon",
    }


def run():
    import subprocess
    import sys

    print("Reconnaissance Suite")
    print("1) Simple port scan")
    print("2) OS detection")
    print("3) Exit")

    choice = input("Choose option: ").strip()

    if choice == "1":
        target = input("Target IP: ").strip()
        subprocess.run(["nmap", "-F", target], check=False)
    elif choice == "2":
        target = input("Target IP: ").strip()
        subprocess.run(["nmap", "-v", "-Pn", "-O", target], check=False)