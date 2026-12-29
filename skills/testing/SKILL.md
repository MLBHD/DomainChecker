---
name: testing
description: Test DomainChecker with a fixed set of safe inputs and check the output. Use after any change to domainchecker.py and before opening a pull request.
---

# Testing DomainChecker

Run these tests after every change to `domainchecker.py`. Report each one as pass or fail, and show the actual output for any fail.

## Rules
- Only look domains up. Never open, visit or scan them.
- Never print or read `.env` or API keys.
- Test domains (`eicar.org`, `malware.wicar.org`) are harmless test sites made to look bad to security tools. Results can change, so compare the risk level, not exact numbers.

## Step 1: Quick checks (no network needed)
Run these first. They need no API keys.

```
python -m py_compile domainchecker.py
pylint $(git ls-files '*.py') --fail-under=8
printf 'not a domain!\nn\n' | python domainchecker.py
```

Pass if the script compiles, pylint is 8 or higher, and the last command prints an invalid input message without crashing.

## Step 2: Input tests
Run `python domainchecker.py` and type each input.

| Input | Expected result |
|-------|-----------------|
| `example.com` | IP found, VirusTotal 0, VirusTotal (IP) 1, AbuseIPDB 0, risk **Medium**, 0 skipped |
| `www.example.com` | Subdomain accepted, works like above |
| `8.8.8.8` | Accepted as an IP, VirusTotal (IP) 0 or 1, AbuseIPDB 0, risk **Low** or **Medium** |
| `HTTPS://Example.COM/path` | Cleaned to `example.com`, works like above |
| `bücher.se` | Accepted (converted to `xn--bcher-kva.se`), but did not resolve, no checks and no risk level (exit 2) |
| `not a domain!` | Error: invalid domain or IP, then "Try again? (y/n)" |
| `999.1.1.1` | Error: invalid input, then "Try again? (y/n)" |
| `doesnotexist.invalid` | Error: domain did not resolve an IP, no checks and no risk level (exit 2)|
| `eicar.org` | A few vendors flag it, risk probably **Medium** |
| `malware.wicar.org` | Many vendors flag it, risk probably **High** |

Important: a check that returned `None` counts as **skipped**, never as clean. A skipped check must never be shown as 0 warnings.

## Step 3: Missing key test
1. Temporarily rename `.env` to `.env.bak` (do not open it).
2. Run `example.com`. The script must not crash. It must print two warnings, VirusTotal and AbuseIPDB will show as skipped, and the risk level **unknown**.
3. Rename `.env.bak` back to `.env`.

## Step 4: Command-line tests

Run these in Git Bash. To see the exit code, run `echo $?` right after a command.

| Command | Expected result |
|---------|-----------------|
| `python domainchecker.py example.com` | Checks the domain without asking for input, exit 0 |
| `python domainchecker.py "not a domain!"` | Error: invalid domain or IP address, exit 1 |
| `python domainchecker.py --version` | Display version information, exit 0 |
| `python domainchecker.py --help` | Display help information, exit 0 |
| `python domainchecker.py --wrong` | Error: unrecognized arguments, exit 2 |
| `python domainchecker.py < /dev/null` | Prints "Interrupted by user.", exit 130 |

## Report
End with a short table: test, pass or fail. If anything failed, say what was expected, what happened, and which function is the likely cause. Do not fix anything unless asked.
