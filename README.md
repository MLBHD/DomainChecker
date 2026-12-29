# DomainChecker

A small command-line tool that looks up a domain or IP address and shows a risk level.

## Purpose and goal
Checking whether a domain or IP address is suspicious normally means visiting several
websites by hand. DomainChecker does this in one step: you enter a domain or an IP
address, and it asks VirusTotal and AbuseIPDB about it, then prints a risk level
(low, medium, high or unknown). It is meant for students and beginners in IT security
who want a quick first opinion. It only looks things up through the services and never
visits the domain itself. The risk level is advice, not proof, because services can
flag harmless sites by mistake.

## Requirements
- Python 3.9 or newer
- The packages in `requirements.txt`: `requests` and `python-dotenv`
- Optional: your own free API keys for VirusTotal and AbuseIPDB
    - Make an account for each service and get your API key. Do not share your keys with anyone
    - Without the keys, the checks are skipped and a warning is printed
    - Risk level will be unknown if keys are not present
- Internet connection is required to run the script as it uses DNS lookup and API calling
- Tested on Windows (Python 3.15) and Ubuntu in CI (Python 3.12)

## Installation
1. Clone the repository:
   ```
   git clone https://github.com/MLBHD/DomainChecker.git
   cd DomainChecker
   ```
2. Install the packages:
   ```
   pip install -r requirements.txt
   ```
3. Copy the example settings file (skip this step if you already have a .env file):

   Windows (Command Prompt):
   ```
   copy .env.example .env
   ```
   Linux and macOS:
   ```
   cp .env.example .env
   ```
4. Open `.env` and replace the placeholders with your own keys. Never share this file
   or commit it. It is listed in `.gitignore`.

## Usage
Run the script and type a domain or an IP address when asked:
```
python domainchecker.py
```
Or give the domain or IP address directly, and the script does not ask:
```
python domainchecker.py example.com
```
Example with `example.com`:
```
Enter a domain or IP address: example.com
Domain: example.com
IP address: 104.20.23.154
Malicious reports from VirusTotal (domain): 0
Malicious reports from VirusTotal (IP): 1
AbuseIPDB score: 0
Risk level: medium
```

![DomainChecker running on example.com](docs/example-com.png)

![DomainChecker running on doesnotexist.invalid](docs/exit-code-2.png)

### Options
| Flag or argument | What it does |
|------------------|--------------|
| `target` (optional) | The domain or IP address to check. If left out, the script asks for it. It is cleaned and checked like typed input. If it is not valid, the script prints an error and exits with code 1 (it does not ask again) |
| `--version` | Prints the version number and exits |
| `--help`, `-h` | Shows the usage text and exits |

```
python domainchecker.py example.com
python domainchecker.py --version
python domainchecker.py --help
```

### Exit codes
The script ends with an exit code that tells you what happened. This is useful when
you run it from another script.

| Code | Meaning | When it happens |
|------|---------|-----------------|
| 0 | OK | The check finished. This includes missing API keys, because a missing key only skips that check and gives a warning. |
| 1 | Invalid input | The input is not a valid domain or IP address, for example `999.1.1.1`, and you answered `n` to "try again". It also happens when you give an invalid target on the command line, like `python domainchecker.py 999.1.1.1`. |
| 2 | Not resolved | The domain did not resolve an IP address, for example `doesnotexist.invalid` (see the note below). This also happens for a domain when there is no internet connection. |
| 3 | Environment error | A required package is missing, or Python is older than 3.9. |
| 130 | Interrupted | You pressed Ctrl+C, or the input ended before an answer was given. |

> **Note:** `argparse` also uses exit code `2` when you give an unknown flag, for
> example `--foo`. So code `2` can mean either "the domain did not resolve an IP
> address" or "wrong command-line option". The error message tells you which one it is.

To see the code after a run:

Linux and macOS:
```
echo $?
```
Windows PowerShell:
```
echo $LASTEXITCODE
```
Windows Command Prompt:
```
echo %ERRORLEVEL%
```

## How it works

```mermaid
flowchart TD
    A([Start]) --> B{"Required package missing?"}
    B -- yes --> E3([Exit 3])
    B -- no --> C{"Flags given?"}
    C -- "--version or --help" --> D[Print the text]
    D --> E0([Exit 0])
    C -- "unknown flag" --> E2([Exit 2])
    C -- none --> F{"Python older than 3.9?"}
    F -- yes --> E3
    F -- no --> G[Warn if API keys are missing]
    G --> G2{"Domain given as an argument?"}
    G2 -- yes --> I[Clean the input]
    G2 -- no --> H[Ask for a domain or IP address]
    H --> I
    I --> J{"Valid domain or IP?"}
    J -- no --> K{"Typed input, and user answers y to try again?"}
    K -- yes --> H
    K -- no --> E1([Exit 1])
    J -- yes --> L[DNS lookup]
    L --> M{"IP found?"}
    M -- no --> E2
    M -- yes --> N["VirusTotal check, skipped if it fails"]
    N --> O["AbuseIPDB check, skipped if it fails"]
    O --> P["Risk level: the worse of VirusTotal domain, VirusTotal IP and AbuseIPDB"]
    P --> Q[Print the result]
    Q --> E0
```

Pressing Ctrl+C, or ending the input, at any point ends the script with exit code 130.
