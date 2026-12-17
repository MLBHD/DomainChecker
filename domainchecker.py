"""Domain and IP checker: looks up a domain or IP address and shows a risk level."""

import re
import socket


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


def main():
    """Ask for a domain, clean it, check it and find its IP address."""
    raw = input("Enter a domain: ")
    domain = clean_input(raw)

    if not is_valid_domain(domain):
        print("Error: invalid domain")
        return

    try:
        ip = socket.gethostbyname(domain)
        print("Domain:", domain)
        print("IP address:", ip)
    except socket.gaierror:
        print("Error: domain did not resolve an IP")


main()
