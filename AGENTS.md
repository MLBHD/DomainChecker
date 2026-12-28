# AGENTS.md

Python script that checks a domain or IP address and prints a risk level. School project, so keep it simple.

## Project map

- `domainchecker.py`: the whole script
- `skills/security-reviewer/`: checks your changes for security and privacy problems, used before every commit
- `skills/testing/`: test steps to run after every change of the python script to ensure it passes all tests
- `VISION.md`: shows the project ideas and what to do in the future
- `.github/workflows/ci.yml`: this tests the script with smoke tests and pylint in the CI pipeline to ensure the code works correctly
- `.github/workflows/security.yml`: tests the security of all changes when it goes through the CI pipeline. It includes bandit-test, pip-audit (for vulnerable packages) and detection of secrets
- `README.md`: what the script does and how to install and use it
- `docs/`: it holds pictures of two different runs of the script. They are shown in the README
- `requirements.txt`: used during setup to install required packages
- `.env.example`: placeholder for API keys, has to be changed into .env for the script to work

## Working With Me

- I am a beginner. Explain in plain words, one small step at a time
- Give hints and let me write the code, unless I ask for the full answer
- Code, comments and commit messages in English

## Setup Commands

- Install packages with `pip install -r requirements.txt`
- Run the script with `python domainchecker.py`
- Check style with `pylint domainchecker.py --fail-under=8`

## Code Style

- Keep everything in `domainchecker.py`
- Use the standard library where possible
- Short functions with a one-line docstring
- Plain `if`, `for`, `while` and `try/except`
- Use `timeout=10` on every web request
- A check that fails returns `None` and counts as skipped, never as clean

## Testing

- Test with `example.com`, `8.8.8.8` and `doesnotexist.invalid`
- Run the script after every change
- Never visit or scan the domains, only look them up

## Security

- Never read, print or commit `.env` or API keys
- Read keys with `os.environ.get()` only
- Keep `.env` and `report_*.txt` in `.gitignore`
- Public IP addresses may be saved, no names or emails

## Skills

- Before every commit, follow `skills/security-reviewer/SKILL.md`
- After every change to `domainchecker.py`, follow `skills/testing/SKILL.md`

## Git

- Commit after each small step that works
- One branch and pull request per change
- The pipeline must be green before merging
