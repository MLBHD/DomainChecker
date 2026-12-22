"""Domain and IP checker: looks up a domain or IP address and shows a risk level."""

import ipaddress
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

def is_ip(text):
    """True if the text is a valid IP address, for example 8.8.8.8"""
    try:
        ipaddress.ip_address(text)
        return True
    except ValueError:
        return False

def unsafe_test():
    """This function is unsafe. It is for testing purposes only."""
    eval(input())

def main():
    """Ask for a domain or IP address, clean it, check it and find its IP address."""
    while True:
        raw = input("Enter a domain or IP address: ")
        domain = clean_input(raw)

        if is_ip(domain) or is_valid_domain(domain):
            break

        print("Error: invalid domain or IP address, please try again.")
        again = input("Do you want to try again? (y/n): ")
        if again.lower() != "y":
            return

    try:
        ip = socket.getaddrinfo(domain, None, socket.AF_UNSPEC)[0][4][0]
        print("Domain:", domain)
        print("IP address:", ip)
    except socket.gaierror:
        print("Error: domain did not resolve an IP")


main()
