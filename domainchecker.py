"""Domain and IP checker: looks up a domain or IP address and shows a risk level."""

import ipaddress
import re
import socket
import os
import argparse
import sys

VERSION = "0.3.3"
MIN_PYTHON = (3, 9)  # minimum required Python version
EXIT_OK = 0
EXIT_INVALID_INPUT = 1
EXIT_NO_RESOLVE = 2
EXIT_INTERRUPTED = 130
EXIT_ENVIRONMENT = 3

try:
    from dotenv import load_dotenv
    import requests
except ImportError as error:
    print(f"Error: missing required package '{error.name}'. "
          "Please run 'pip install -r requirements.txt'")
    sys.exit(EXIT_ENVIRONMENT)

load_dotenv()
VT_API_KEY = os.environ.get("VT_API_KEY")
ABUSEIPDB_API_KEY = os.environ.get("ABUSEIPDB_API_KEY")

def parse_arguments():
    """Parse command-line arguments for the Domain and IP checker."""
    parser = argparse.ArgumentParser(description="Domain and IP checker")
    parser.add_argument("--version", action="version", version=f"DomainChecker {VERSION}")
    parser.add_argument("target", nargs="?",
                        help="domain or IP address to check (if left out, the script asks for it)")
    return parser.parse_args()

def check_python_version():
    """Check if the current Python version meets the minimum requirement."""
    if sys.version_info < MIN_PYTHON:
        print(f"Error: Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} or higher is required, "
              f"you have {sys.version_info.major}.{sys.version_info.minor}.")
        sys.exit(EXIT_ENVIRONMENT)

def warn_missing_keys():
    """Warn the user if any API keys are missing."""
    if not VT_API_KEY:
        print("Warning: VirusTotal API key is missing. "
              "Please set VT_API_KEY in your .env file to enable VirusTotal checks.")
    if not ABUSEIPDB_API_KEY:
        print("Warning: AbuseIPDB API key is missing. "
              "Please set ABUSEIPDB_API_KEY in your .env file to enable AbuseIPDB checks.")

def clean_input(text):
    """Remove spaces, capital letters, https:// and anything after a /"""
    text = text.strip().lower()
    text = text.replace("https://", "").replace("http://", "")
    text = text.split("/")[0]
    try:
        # Convert names like bücher.se to plain ASCII (punycode): xn--bcher-kva.se
        text = text.encode("idna").decode("ascii")
    except UnicodeError:
        pass  # leave it as it is, the validity check will reject it
    return text

def is_valid_domain(text):
    """True if the text looks like a domain, for example example.com"""
    pattern = r"^([a-z0-9-]+\.)+(xn--[a-z0-9-]+|[a-z]{2,})$"
    return re.match(pattern, text) is not None

def is_ip(text):
    """True if the text is a valid IP address, for example 8.8.8.8"""
    try:
        ipaddress.ip_address(text)
        return True
    except ValueError:
        return False

def check_virustotal(target, is_an_ip):
    """Check the target against VirusTotal."""
    if not VT_API_KEY:
        return None # no key, so skip this check
    try:
        kind = "ip_addresses" if is_an_ip else "domains"
        url = "https://www.virustotal.com/api/v3/" + kind + "/" + target
        response = requests.get(url, headers={"x-apikey": VT_API_KEY}, timeout=10)
        if response.status_code != 200:
            return None  # something went wrong, so skip this check
        stats = response.json()["data"]["attributes"]["last_analysis_stats"]
        return stats["malicious"]
    except (requests.RequestException, KeyError, ValueError):
        return None  # the request or the answer failed, so skip this check

def check_abuseipdb(ip):
    """Check the IP against AbuseIPDB."""
    if not ABUSEIPDB_API_KEY:
        return None  # no key, so skip this check

    try:
        response = requests.get(
            "https://api.abuseipdb.com/api/v2/check",
            headers={"Key": ABUSEIPDB_API_KEY, "Accept": "application/json"},
            params={"ipAddress": ip, "maxAgeInDays": 90},
            timeout=10,
        )
        if response.status_code != 200:
            return None
        return response.json()["data"]["abuseConfidenceScore"]
    except (requests.RequestException, KeyError, ValueError):
        return None  # the request or the answer failed, so skip this check

def malicious_level(malicious):
    """Return low, medium or high for the VirusTotal count, or None if skipped."""
    if malicious is None:
        return None
    if malicious >= 5:            # 5 or more
        return "high"
    if 1 <= malicious <= 4:            # 1 to 4
        return "medium"
    return "low"

def abuse_level(score):
    """Return low, medium or high for the AbuseIPDB score, or None if skipped."""
    if score is None:
        return None
    if score >= 75:            # 75 or more
        return "high"
    if 50 <= score < 75:            # 50 to 74
        return "medium"
    return "low"

def get_risk(malicious, malicious_ip, score):
    """Return the worse of the three levels, or unknown if all three checks were skipped."""
    levels = [malicious_level(malicious), malicious_level(malicious_ip), abuse_level(score)]
    if "high" in levels:
        return "high"
    if "medium" in levels:
        return "medium"
    if "low" in levels:
        return "low"
    return "unknown"

def ask_for_domain():
    """Ask until the input is valid. Return the cleaned input, or None if the user gives up."""
    while True:
        raw = input("Enter a domain or IP address: ")
        domain = clean_input(raw)

        if is_ip(domain) or is_valid_domain(domain):
            return domain

        print("Error: invalid domain or IP address, please try again.")
        again = input("Do you want to try again? (y/n): ")
        if again.lower() != "y":
            return None

def print_result(label, value):
    """Print one check result, or that it was skipped."""
    if value is None:
        print(f"{label}: skipped (no API key or error)")
    else:
        print(f"{label}: {value}")

def main():
    """Get a domain or IP address, check its reputation and print the risk level."""
    args = parse_arguments()
    check_python_version()
    warn_missing_keys()
    if args.target is not None:
        domain = clean_input(args.target)
        if not (is_ip(domain) or is_valid_domain(domain)):
            print("Error: invalid domain or IP address.")
            return EXIT_INVALID_INPUT
    else:
        domain = ask_for_domain()
        if domain is None:
            return EXIT_INVALID_INPUT

    try:
        malicious = None
        ip = socket.getaddrinfo(domain, None, socket.AF_UNSPEC)[0][4][0]
        if not is_ip(domain):
            print("Domain:", domain)
        print("IP address:", ip)
        if not is_ip(domain):
            malicious = check_virustotal(domain, is_an_ip=False)
        malicious_ip = check_virustotal(ip, is_an_ip=True)
        abuse_score = check_abuseipdb(ip)
        if not is_ip(domain):
            print_result("Malicious reports from VirusTotal (domain)", malicious)
        print_result("Malicious reports from VirusTotal (IP)", malicious_ip)
        print_result("AbuseIPDB score", abuse_score)
        print ("Risk level:", get_risk(malicious, malicious_ip, abuse_score))
        return EXIT_OK
    except socket.gaierror:
        print("Error: domain did not resolve an IP. "
              "Check if the domain is valid or if your internet connection is working.")
        return EXIT_NO_RESOLVE


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyboardInterrupt, EOFError):
        print("\nInterrupted by user.")
        sys.exit(EXIT_INTERRUPTED)
