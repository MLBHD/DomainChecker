# Vision

## Problem

You get a link or an IP address and want to know if it looks suspicious before you
trust it. Checking by hand means visiting several websites and comparing the answers.

## Goal

DomainChecker is a small command-line tool. You type in a domain or an IP address, and it
collects public information from a few free services and shows a simple risk level.

## Who it is for

- Students learning about IT and cyber security
- Anyone who wants a quick first look at a domain or IP address

## What it does

- Accepts a domain (also subdomains and international names) or an IP address
- Finds the IP address of a domain with a DNS lookup
- Asks VirusTotal and AbuseIPDB for warnings
- Counts the warnings and shows a risk level: Low, Medium or High
- Prints the report to the terminal
- Accepts the domain or IP address as a command-line argument
- Checks for missing packages, Python version and missing API keys
- Exit codes:
    - 0: Check is finished
    - 1: Invalid input
    - 2: Not resolved or unknown flag
    - 3: Environment error
    - 130: Interrupted

## What it does not do

- It does not prove that a domain is safe or dangerous, it only gives a first indication
- It does not scan or connect to the target itself, it only looks things up
- It does not store API keys or personal data

## Principles

- **Simple:** easy to read and understand, written at beginner level
- **Honest:** a check that could not be done is shown as skipped, never as clean
- **Safe:** API keys stay in a local `.env` file and are never committed
- **Respectful of the law:** only public data is used, and no personal data is saved

## Success criteria

- A person can enter a domain or IP address and get a clear report in under a minute
- The script handles bad input and missing results without crashing
- Anyone can run it by installing the packages and adding their own free API keys

## Possible next steps

- Add registrar and registration date, open ports and hostnames
- RDAP information in the report
- Checking several domains from a file
- Save the report as a `.txt` file
