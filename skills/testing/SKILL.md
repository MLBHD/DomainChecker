---
name: testing
description: Test DomainChecker with a fixed set of safe inputs and check the output. Use after any change to domaincheck.py and before opening a pull request.
---

# Testing DomainChecker

Run these tests after every change to `domainchecker.py`. Report each one as pass or fail, and show the actual output for any fail.

## Rules
- Only look domains up. Never open, visit or scan them.
- Never print or read `.env` or API keys.
- Test domains (`eicar.org`, `malware.wicar.org`) are harmless test sites made to look bad to security tools. Results can change, so compare the risk level, not exact numbers.
- Delete any `report_*.txt` made during testing. They are in `.gitignore`, but never commit them.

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
| `example.com` | IP found, VirusTotal 0, AbuseIPDB 0, risk **Low**, 0 skipped |
| `www.example.com` | Subdomain accepted, works like above |
| `8.8.8.8` | Accepted as an IP, VirusTotal 0, AbuseIPDB 0, risk **Low** |
| `HTTPS://Example.COM/path` | Cleaned to `example.com`, works like above |
| `bücher.se` | Accepted (converted to `xn--bcher-kva.se`), no "invalid domain" error |
| `not a domain!` | Error: invalid domain or IP, then "Try again? (y/n)" |
| `999.1.1.1` | Error: invalid input, then "Try again? (y/n)" |
| `doesnotexist.invalid` | Error: domain did not resolve an IP, domain checks still run, VirusTotal None, risk **Low**, 2 skipped |
| `eicar.org` | A few vendors flag it, risk probably **Medium** |
| `malware.wicar.org` | Many vendors flag it, risk probably **High** |

Important: a check that returned `None` counts as **skipped**, never as clean. A skipped check must never be shown as 0 warnings.

## Step 3: Save step
1. Run `example.com` and answer `y` to "Save report to file?".
2. Check that `report_example.com.txt` exists and contains the domain, the IP, the check results and the risk level.
3. Check that it contains no API key and no names or emails.
4. Delete the file.

## Step 4: Missing key test
1. Temporarily rename `.env` to `.env.bak` (do not open it).
2. Run `example.com`. The script must not crash. Both checks must show as skipped.
3. Rename `.env.bak` back to `.env`.

## Report
End with a short table: test, pass or fail. If anything failed, say what was expected, what happened, and which function is the likely cause. Do not fix anything unless asked.
