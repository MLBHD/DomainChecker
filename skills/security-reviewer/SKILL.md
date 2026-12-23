---
name: security-reviewer
description: Review a change for security and privacy problems before it is committed or a pull request is opened. Use before every commit to a branch that will become a pull request.
---

# Security review for DomainChecker

Review only what has changed. Report problems, do not fix them unless asked.

## Rules
- Never read, print or open `.env`. Never show an API key, not even part of one.
- Never visit or scan a domain. Only look it up through the APIs.
- Public IP addresses may be saved. Names, emails and other personal data may not.

## Step 1: Look at the change
```
git status
git diff main...HEAD --stat
git diff main...HEAD
```
If there are uncommitted changes, also run `git diff`.

## Step 2: Checklist
Go through each item and answer pass or fail.

**Secrets**
- [ ] `.env` is not in `git status` or in the diff
- [ ] `.gitignore` contains `.env` and `report_*.txt`
- [ ] `.env.example` has placeholders only, like `your_key_here`
- [ ] No key, token or password written directly in any `.py` file
- [ ] Keys are read with `os.environ.get()` only
- [ ] Keys are not printed, logged, saved in a report or put in an error message

**Input and requests**
- [ ] User input goes through `clean_input` and validation before it is used
- [ ] Every `requests.get` or `requests.post` has a `timeout`
- [ ] No `verify=False` anywhere
- [ ] The script only calls the API services, never the domain being checked
- [ ] A failed or missing check returns `None` and is counted as skipped, never as clean

**Dangerous code**
- [ ] No `eval`, `exec`, `os.system`, `subprocess` with `shell=True`, or `pickle`
- [ ] No user input put into a file path without cleaning (the report file name uses the cleaned target)

**Personal data**
- [ ] Saved reports contain only the domain, public IP, check results and risk level
- [ ] No names, emails or other personal details from WHOIS or RDAP are saved or printed to a file

**Packages**
- [ ] New packages in `requirements.txt` are needed, well known and spelled correctly
- [ ] No package is added only to run a quick test

**Pipeline**
- [ ] Workflow files use no secrets and print no secrets
- [ ] `security.yml` still runs Bandit, pip-audit and detect-secrets

## Step 3: Report
Finish with a short list:

1. **Result:** safe to commit, or fix first
2. **Problems:** for each one, the file, the line, what is wrong and why it matters
3. **Suggested fix:** one line per problem

If everything passes, say so in one line. Do not list every passed item.
