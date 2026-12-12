"""Web Vulnerability Scanner module - comprehensive security scanning."""


def get_info():
    return {
        "name": "Vulnerous-web",
        "description": "Web vulnerability scanner with multiple security checks",
        "category": "web",
    }


def url_maker(url):
    import re
    from urllib.parse import urlsplit
    if not re.match(r"http(s?):", url):
        url = "http://" + url
    parsed = urlsplit(url)
    host = parsed.netloc
    if host.startswith("www."):
        host = host[4:]
    return host


def display_time(seconds, granularity=3):
    result = []
    seconds = seconds + 1
    intervals = (("h", 3600), ("m", 60), ("s", 1))
    for name, count in intervals:
        value = seconds // count
        if value:
            seconds -= value * count
            result.append("{}{}".format(value, name))
    return " ".join(result[:granularity])


def vul_info(val):
    result = ""
    if val == "c":
        result = "\033[41m critical \033[0m"
    elif val == "h":
        result = "\033[100m high \033[0m"
    elif val == "m":
        result = "\033[43m medium \033[0m"
    elif val == "l":
        result = "\033[44m low \033[0m"
    else:
        result = "\033[42m info \033[0m"
    return result


class bcolors:
    HEADER = "\033[95m"
    OKBLUE = "\033[94m"
    OKGREEN = "\033[92m"
    WARNING = "\033[93m"
    BADFAIL = "\033[91m"
    ENDC = "\033[0m"
    BOLD = "\033[1m"
    UNDERLINE = "\033[4m"


proc_high = bcolors.BADFAIL + "●" + bcolors.ENDC
proc_med = bcolors.WARNING + "●" + bcolors.ENDC
proc_low = bcolors.OKGREEN + "●" + bcolors.ENDC


def helper():
    print(bcolors.OKBLUE + "Information:" + bcolors.ENDC)
    print("------------")
    print("\t./Source.py example.com: Scans the domain example.com")
    print("\t./Source.py --update   : Updates the scanner to the latest version.")
    print("\t./Source.py --help     : Displays this help context.")
    print(bcolors.OKBLUE + "Interactive:" + bcolors.ENDC)
    print("------------")
    print("\tCtrl+C: Skips current test.")
    print("\tCtrl+Z: Quits Source.")
    print(bcolors.OKBLUE + "Legends:" + bcolors.ENDC)
    print("--------")
    print("\t[" + proc_high + "]: Scan process may take longer times (not predictable).")
    print("\t[" + proc_med + "]: Scan process may take less than 10 minutes.")
    print("\t[" + proc_low + "]: Scan process may take less than a minute or two.")
    print(bcolors.OKBLUE + "Vulnerability Information:" + bcolors.ENDC)
    print("--------------------------")
    print("\t" + vul_info("c") + ": Requires immediate attention as it may lead to compromise or service unavailability.")
    print("\t" + vul_info("h") + "    : May not lead to an immediate compromise, but there are high chances of probability.")
    print("\t" + vul_info("m") + "  : Attacker may correlate multiple vulnerabilities of this type to launch a sophisticated attack.")
    print("\t" + vul_info("l") + "     : Not a serious issue, but it is recommended to attend the finding.")
    print("\t" + vul_info("i") + "    : Not classified as a vulnerability, simply an useful informational alert to be considered.\n")


def clear_line():
    import sys
    sys.stdout.write("\033[F")
    sys.stdout.write("\033[K")


def logo():
    import sys
    print(
        "\033[91m                                                   \n"
        "               (                                    \n"
        " (   (    (   )\          (   (           (        \n"
        " )\  )\  ))\ ((_) (      ))\  )(    (    ))\  (    \n"
        "((_)((_)/((_) _   )\ )  /((_)(()\   )\  /((_) )\   \n"
        " \ \ / /(_))( | | _(_/( (_))   ((_) ((_)(_))( ((_)  \n"
        "  \ V / | || || || ' \))/ -_) | '_|/ _ \| || |(_-<  \n"
        "   \_/   \_,_||_||_||_| \___| |_|  \___/ \_,_|/__/  \n"
        "\033[0m"
    )


class Spinner:
    busy = False
    delay = 0.05

    @staticmethod
    def spinning_cursor():
        while True:
            for cursor in "|/\\":
                yield cursor

    def __init__(self, delay=None):
        if delay and float(delay):
            self.delay = delay
        self.spinner_generator = self.spinning_cursor()

    def start(self):
        self.busy = True
        import threading
        threading.Thread(target=self._spin).start()

    def _spin(self):
        while self.busy:
            import sys
            sys.stdout.write(next(self.spinner_generator))
            sys.stdout.flush()
            sys.stdout.write("\b")
            import time
            time.sleep(self.delay)

    def stop(self):
        self.busy = False
        import time
        time.sleep(self.delay)


spinner = Spinner()


# Tool definitions - can be extended by contributors
tool_names = [
    ["host", "Host - Checks for existence of IPV6 address.", "host", 1],
    ["aspnet_config_err", "ASP.Net Misconfiguration - Checks for ASP.Net Misconfiguration.", "wget", 1],
    ["wp_check", "WordPress Checker - Checks for WordPress Installation.", "wget", 1],
    ["drp_check", "Drupal Checker - Checks for Drupal Installation.", "wget", 1],
    ["joom_check", "Joomla Checker - Checks for Joomla Installation.", "wget", 1],
]

tool_cmd = [
    ["host ", ""],
    ["wget -O temp_aspnet_config_err --tries=1 ", "/%7C~.aspx"],
    ["wget -O temp_wp_check --tries=1 ", "/wp-admin"],
    ["wget -O temp_drp_check --tries=1 ", "/user"],
    ["wget -O temp_joom_check --tries=1 ", "/administrator"],
]

tool_resp = [
    ["Does not have an IPv6 Address. It is good to have one.", "i", 1],
    ["ASP.Net is misconfigured to throw server stack errors on screen.", "m", 2],
    ["WordPress Installation Found. Check for vulnerabilities corresponds to that version.", "i", 3],
    ["Drupal Installation Found. Check for vulnerabilities corresponds to that version.", "i", 4],
    ["Joomla Installation Found. Check for vulnerabilities corresponds to that version.", "i", 5],
]

tool_status = [
    ["has IPv6", 1, proc_low, "< 15s", "ipv6", ["not found", "has IPv6"]],
    ["Server Error", 0, proc_low, "< 30s", "asp.netmisconf", ["unable to resolve host address", "Connection timed out"]],
    ["wp-login", 0, proc_low, "< 30s", "wpcheck", ["unable to resolve host address", "Connection timed out"]],
    ["drupal", 0, proc_low, "< 30s", "drupalcheck", ["unable to resolve host address", "Connection timed out"]],
    ["joomla", 0, proc_low, "< 30s", "joomlacheck", ["unable to resolve host address", "Connection timed out"]],
]


def check_internet():
    import os
    os.system("ping -c1 github.com > rs_net 2>&1")
    if "0% packet loss" in open("rs_net").read():
        val = 1
    else:
        val = 0
    os.system("rm rs_net > /dev/null 2>&1")
    return val


def run_scan(target):
    """Run a vulnerability scan against the target."""
    target = url_maker(target)
    import os
    import subprocess
    import random
    import string
    import threading
    import signal
    from urllib.parse import urlsplit

    # Clear previous scan files
    os.system("rm -f te* > /dev/null 2>&1")
    os.system("clear")
    logo()

    print(
        bcolors.BG_HEAD_TXT
        + "[ Checking Available Security Scanning Tools Phase... Initiated. ]"
        + bcolors.ENDC
    )

    unavail_tools = 0
    unavail_tools_names = list()

    # Pre-check available tools
    rs_avail_tools = 0
    while rs_avail_tools < len(tool_names):
        precmd = tool_names[rs_avail_tools][2]
        try:
            p = subprocess.Popen(
                [precmd], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True
            )
            output, err = p.communicate()
            val = output
            val = val + err
        except Exception:
            print(
                bcolors.BG_ERR_TXT
                + "Source was terminated abruptly..."
                + bcolors.ENDC
            )
            return
        if b"not found" in val:
            print(
                bcolors.OKBLUE
                + tool_names[rs_avail_tools][2]
                + bcolors.ENDC
                + bcolors.BADFAIL
                + "...unavailable."
                + bcolors.ENDC
            )
            for scanner_index, scanner_val in enumerate(tool_names):
                if scanner_val[2] == tool_names[rs_avail_tools][2]:
                    scanner_val[3] = 0
                    unavail_tools_names.append(tool_names[rs_avail_tools][2])
                    unavail_tools = unavail_tools + 1
        else:
            print(
                bcolors.OKBLUE
                + tool_names[rs_avail_tools][2]
                + bcolors.ENDC
                + bcolors.OKGREEN
                + "...available."
                + bcolors.ENDC
            )
        rs_avail_tools = rs_avail_tools + 1
        clear_line()

    unavail_tools_names = list(set(unavail_tools_names))
    if unavail_tools == 0:
        print(bcolors.OKGREEN + "All Scanning Tools are available." + bcolors.ENDC)
    else:
        print(
            bcolors.WARNING
            + "Some of these tools "
            + bcolors.BADFAIL
            + str(unavail_tools_names)
            + bcolors.ENDC
            + bcolors.WARNING
            + " are unavailable. Source can still perform tests by excluding these tools from the tests. Please install these tools to fully utilize the functionality of Source."
            + bcolors.ENDC
        )

    print(
        bcolors.BG_ENDL_TXT
        + "[ Checking Available Security Scanning Tools Phase... Completed. ]"
        + bcolors.ENDC
    )
    print("\n")

    print(
        bcolors.BG_HEAD_TXT
        + "[ Preliminary Scan Phase Initiated... Loaded "
        + str(len(tool_names))
        + " vulnerability checks.  ]"
        + bcolors.ENDC
    )

    tool = 0
    tool_checks = len(tool_names)
    rs_vul_list = []
    rs_skipped_checks = 0

    while tool < len(tool_names):
        print(
            "[" + tool_status[tool][3] + tool_status[tool][4] + "] Deploying "
            + str(tool + 1)
            + "/"
            + str(tool_checks)
            + " "
            + bcolors.OKBLUE
            + tool_names[tool][2]
            + bcolors.ENDC,
        )

        if tool_names[tool][3] == 0:
            print(
                bcolors.WARNING + "...Scanning Tool Unavailable. Auto-Skipping Test..." + bcolors.ENDC
            )
            rs_skipped_checks = rs_skipped_checks + 1
            tool = tool + 1
            continue

        spinner.start()
        scan_start = __import__("time").time()
        temp_file = "temp_" + tool_names[tool][1]
        cmd = tool_cmd[tool][0] + target + tool_cmd[tool][1] + " > " + temp_file + " 2>&1"

        try:
            subprocess.check_output(cmd, shell=True)
        except KeyboardInterrupt:
            pass

        spinner.stop()
        scan_stop = __import__("time").time()
        elapsed = scan_stop - scan_start
        print(
            bcolors.OKBLUE
            + "\b...Completed in "
            + display_time(int(elapsed))
            + bcolors.ENDC
            + "\n"
        )
        clear_line()

        rs_tool_output_file = open(temp_file).read()
        if tool_status[tool][2] == 0:
            if tool_status[tool][1].lower() in rs_tool_output_file.lower():
                vul_remed_info(tool, tool_resp[tool][1], tool_resp[tool][2])
                rs_vul_list.append(tool_names[tool][1] + "*" + tool_names[tool][2])
        else:
            if any(i in rs_tool_output_file for i in tool_status[tool][5]):
                pass
            else:
                vul_remed_info(tool, tool_resp[tool][1], tool_resp[tool][2])
                rs_vul_list.append(tool_names[tool][1] + "*" + tool_names[tool][2])

        tool = tool + 1

    print(bcolors.BG_ENDL_TXT + "[ Preliminary Scan Phase Completed. ]" + bcolors.ENDC)
    print("\n")

    # Report generation
    print(bcolors.BG_HEAD_TXT + "[ Report Generation Phase Initiated. ]" + bcolors.ENDC)
    if len(rs_vul_list) == 0:
        print("\t" + bcolors.OKGREEN + "No Vulnerabilities Detected." + bcolors.ENDC)
    else:
        with open("Vulnerous-Vulnerability-Report", "a") as report:
            rs_vul = 0
            while rs_vul < len(rs_vul_list):
                vuln_info = rs_vul_list[rs_vul].split("*")
                report.write(vuln_info[2])
                report.write("\n------------------------\n\n")
                temp_report_name = "temp_" + vuln_info[1]
                try:
                    with open(temp_report_name, "r") as temp_report:
                        data = temp_report.read()
                        report.write(data)
                        report.write("\n\n")
                except Exception:
                    pass
                temp_report.close()
                rs_vul = rs_vul + 1

        print(
            "\tComplete Vulnerability Report for "
            + bcolors.OKBLUE
            + target
            + bcolors.ENDC
            + " named "
            + bcolors.OKGREEN
            + "`Vulnerous-Vulnerability-Report`"
            + bcolors.ENDC
            + " is available under the same directory Source resides."
        )

    report.close()

    # Debug scan log
    for file_index, file_name in enumerate(tool_names):
        try:
            with open("temp_" + file_name[1], "r") as temp_report:
                data = temp_report.read()
                with open("Vulnerous-Debug-ScanLog", "a") as report:
                    report.write(file_name[2])
                    report.write("\n------------------------\n\n")
                    report.write(data)
                    report.write("\n\n")
        except Exception:
            break

    print(
        "\tTotal Number of Vulnerability Checks        : "
        + bcolors.BOLD
        + bcolors.OKGREEN
        + str(len(tool_names))
        + bcolors.ENDC
    )
    print(
        "\tTotal Number of Vulnerability Checks Skipped: "
        + bcolors.BOLD
        + bcolors.WARNING
        + str(rs_skipped_checks)
        + bcolors.ENDC
    )
    print(
        "\tTotal Number of Vulnerabilities Detected    : "
        + bcolors.BOLD
        + bcolors.BADFAIL
        + str(len(rs_vul_list))
        + bcolors.ENDC
    )
    print(
        "\tTotal Time Elapsed for the Scan             : "
        + bcolors.BOLD
        + bcolors.OKBLUE
        + display_time(int(sum(
            [float(tool_status[i][3]) for i in range(min(len(tool_status), len(tool_names)))]
        )))
        + bcolors.ENDC
    )
    print("\n")
    print(
        bcolors.BG_ENDL_TXT
        + "[ Report Generation Phase Completed. ]"
        + bcolors.ENDC
    )

    os.system("setterm -cursor on")
    os.system("rm -f te* > /dev/null 2>&1")


def vul_remed_info(v1, v2, v3):
    print(bcolors.BOLD + "Vulnerability Threat Level" + bcolors.ENDC)
    print("\t" + vul_info(v2) + " " + bcolors.WARNING + str(tool_resp[v1][0]) + bcolors.ENDC)
    print(bcolors.BOLD + "Vulnerability Definition" + bcolors.ENDC)
    print("\t" + bcolors.BADFAIL + str(tools_fix[v3 - 1][1]) + bcolors.ENDC)
    print(bcolors.BOLD + "Vulnerability Remediation" + bcolors.ENDC)
    print("\t" + bcolors.OKGREEN + str(tools_fix[v3 - 1][2]) + bcolors.ENDC)


tools_fix = [
    [1, "Not a vulnerability, just an informational alert. The host does not have IPv6 support.",
     "It is recommended to implement IPv6."],
    [2, "Sensitive Information Leakage Detected. The ASP.Net application does not filter out illegal characters in the URL.",
     "It is recommended to filter out special characters in the URL and set a custom error page."],
    [3, "It is not bad to have a CMS in WordPress.",
     "It is recommended to conceal the version of WordPress."],
    [4, "It is not bad to have a CMS in Drupal.",
     "It is recommended to conceal the version of Drupal."],
    [5, "It is not bad to have a CMS in Joomla.",
     "It is recommended to conceal the version of Joomla."],
]