#!/usr/bin/env python3
"""Vulnerous v3.0 - Main entry point replacing killer.sh.

Uses a module system where contributors can add 'modules' dedicated to certain tasks.
"""

import sys
import os

# Add the project directory to the path so we can import modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules import discover_modules, get_modules


def print_colored(text, color_code):
    """Print text with ANSI color code."""
    print(f"{color_code}{text}\033[0m")


def main():
    """Main entry point for Vulnerous."""
    # Discover modules
    discover_modules()
    modules = get_modules()

    # Fetch IPs early
    priv_ip = "127.0.0.1"
    pub_ip = "unknown"
    try:
        import subprocess
        priv_result = subprocess.check_output(
            ["hostname", "-I"], text=True
        ).strip().split()[0]
        priv_ip = priv_result
    except Exception:
        pass

    try:
        import subprocess
        pub_result = subprocess.check_output(
            ["wget", "-qO-", "https://ipecho.net/plain"],
            text=True,
        ).strip()
        pub_ip = pub_result
    except Exception:
        pass

    # Color constants
    RED = "\033[0;31m"
    NC = "\033[0m"
    BG_RED = "\033[0;41m"
    BG_PURPLE = "\033[0;46m"
    BG_GREEN = "\033[0;42m"
    BG_YELLOW = "\033[0;43m"
    BG_CYAN = "\033[0;46m"

    def progress_bar(duration):
        """Simple progress bar."""
        import time
        start = time.time()
        while time.time() - start < duration:
            elapsed = int(time.time() - start)
            percent = min(100, int((elapsed / duration) * 100))
            bar = "█" * (percent // 2) + "░" * (50 - percent // 2)
            print(f"\r|{bar}| {percent}%", end="", flush=True)
            time.sleep(0.1)
        print("\r|" + "█" * 50 + "| 100%")

    def logo():
        """Display the Vulnerous logo."""
        print(
            "\033[91m                                                   \n"
            "               (                                    \n"
            " (   (    (   )\          (   (           (        \n"
            " )\  )\  ))\ ((_) (      ))\  )(    (    ))\  (    \n"
            "((_)((_)/((_) _   )\ )  /((_)(()\   )\  /((_) )\   \n"
            " \ \ / /(_))( | | _(_/( (_))   ((_) ((_)(_))( ((/)  \n"
            "  \ V / | || || || ' \))/ -_) | '_|/ _ \| || |(_-<  \n"
            "   \_/   \_,_||_||_||_| \___| |_|  \___/ \_,_|/__/  \n"
            "\033[0m"
        )

    def init():
        """Initialise the programme."""
        print("\033[106mInitialising programme\033[0m")
        progress_bar(2)
        print("\033[6mFinished Initialisation\033[0m")
        logo()

    def find_ip():
        """Display IP information."""
        print("\033[4mYour Private IP is:\033[0m", priv_ip)
        print("\033[5mYour Public IP is:\033[0m", pub_ip)
        print("\033[1mExiting IP Suite...\033[0m")

    def encryptor():
        """Run the encryptor module."""
        import importlib
        mod = importlib.import_module("modules.encryptor")
        mod.get_info()
        mod.run()

    def web_scanner():
        """Run the web scanner module."""
        import importlib
        mod = importlib.import_module("modules.web_scanner")
        mod.get_info()
        target = input("Enter target URL or IP: ").strip()
        if target:
            mod.run_scan(target)

    def reconnaissance():
        """Run the reconnaissance module."""
        import importlib
        mod = importlib.import_module("modules.recon")
        mod.get_info()
        mod.run()

    def ip_finder():
        """Run the IP finder module."""
        import importlib
        mod = importlib.import_module("modules.ip_finder")
        mod.get_info()
        mod.run()

    # Initialize
    init()

    # Main menu loop
    while True:
        print("\nPlease choose your suite below:")
        print(
            "1) IP Finder suite"
        )
        print(
            "2) Reconnaissance Suite"
        )
        print(
            "3) Encryptor \u00a9 by Ankush"
        )
        print(
            "4) Vulnerous-web \u00a9 by Ankush"
        )
        print("5) Module Browser")
        print("6) Exit Vulnerous.")

        option = input("").strip()

        case_map = {
            "1": lambda: (
                progress_bar(1),
                ip_finder(),
            ),
            "2": lambda: (
                progress_bar(2),
                reconnaissance(),
            ),
            "3": lambda: encryptor(),
            "4": lambda: web_scanner(),
            "5": lambda: browse_modules(modules),
            "6": lambda: exit(
                print(
                    "\nThank you for using Vulnerous, authored by Ankush Sharma. A product of AINC, Creating Code"
                )
                or -1,
            ),
        }

        if option in case_map:
            case_map[option]()
        else:
            print("Wrong input, please enter again!")


def browse_modules(modules):
    """Browser for available modules."""
    print("\nAvailable Modules:")
    for key, mod in sorted(modules.items()):
        print(f"  {mod['name']} - {mod['description']}")
    print("\nPress Enter to return to main menu.")
    input()


if __name__ == "__main__":
    main()