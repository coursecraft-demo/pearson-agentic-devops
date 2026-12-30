# Scoping a vague issue

## What this demo shows

You'll trace a one-line login report to the code, then rewrite the GitHub issue so a coding agent knows what to fix, which files to edit, and how to prove the fix works.

## What you need

- Git 2.31 or later and GitHub CLI (`gh`) 2.3 or later
- Python 3.15 or later and pytest 9.2 or later in the 9.x series (installed below)
- A current Google Chrome release and a GitHub account

A GitHub Free account is enough. This exercise makes no Anthropic API calls. Run the terminal commands in Bash or Zsh on macOS or Linux, or in Windows Subsystem for Linux (WSL).

## Set up

1. Copy `files/checkdesk` to a place you can edit, including its hidden `.github` folder. Open a terminal in your copy.
2. Sign in to GitHub CLI. Choose **HTTPS** and let it authenticate Git. The `workflow` permission lets you push the workflow file.

   ```bash
   gh auth login --hostname github.com --web --scopes workflow
   ```

3. Initialize the repository on `main`.

   ```bash
   git init --initial-branch main
   ```

   If Git needs your name and email, set them for this repository before you commit.

   ```bash
   git config user.name "<your name>"
   ```

   ```bash
   git config user.email "<your email>"
   ```

   ```bash
   git add --all
   ```

   ```bash
   git commit -m "Add checkdesk starter files"
   ```

4. Create a private repository in your GitHub account and push `main`.

   ```bash
   gh repo create checkdesk-issue-scoping --private --source=. --remote=origin --push
   ```

5. Create and activate a virtual environment. Use the command for your installed Python if it is newer than 3.15.

   ```bash
   python3.15 -m venv .venv
   ```

   ```bash
   source .venv/bin/activate
   ```

   ```bash
   python -m pip install "pytest>=9.2,<10"
   ```

6. Sign in to GitHub in Chrome, open your private `checkdesk-issue-scoping` repository, and go to **Issues**. Create an issue with this title and body.

   ```text
   Fix the login error
   ```

   ```text
   Users hit an error on login.
   ```

   The issue is open. The **Actions** tab may show a skipped run from opening it.

## Steps

1. Open **Fix the login error**. Its body still has just the one sentence.
2. In your terminal, find the login code and its tests.

   ```bash
   ls src/auth src/routes tests
   ```

   Look for `login.py` and `session.py` in `src/auth`, `tickets.py` in `src/routes`, and `test_login.py` in `tests`.

3. Read the login code.

   ```bash
   cat src/auth/login.py
   ```

   `normalize_email` trims the email and splits it at `@`. A blank email leaves just one piece, so Python raises a `ValueError`.

4. Run the existing login tests.

   ```bash
   pytest tests/test_login.py
   ```

   Pytest collects two tests and reports `2 passed`. They cover a successful login and a missing password.

5. Click the pencil beside the issue title, paste the new title, and click **Save**. The heading updates and the timeline records the title change.

   ```text
   Return validation message for blank email on login
   ```

6. Open the issue body's **…** menu and click **Edit**. Replace the body with the goal, file limits, and checks below.

   ```markdown
   ## Goal

   A blank or whitespace-only email at login raises an unhandled `ValueError` in `src/auth/login.py`. Return the error "Email is required" instead.

   ## Boundaries

   - Change only `src/auth/login.py` and `tests/test_login.py`.
   - Leave `src/auth/session.py`, `src/routes/tickets.py`, and every configuration file unchanged.

   ## Acceptance checks

   - [ ] Empty or whitespace-only email returns `{"ok": False, "error": "Email is required"}`.
   - [ ] In `tests/test_login.py`, test an empty email and a nonempty password. Assert that response.
   - [ ] Run `pytest -v tests/test_login.py` and paste the new test’s `PASSED` line into the pull request.
   ```

7. Click **Save**. Check that GitHub shows the goal, both file limits, and three unchecked boxes. The Claude Code workflow runs when an issue is opened or assigned, so saving your edits starts no run.

## Clean up

When you're finished, open the `checkdesk-issue-scoping` repository's **Settings** on GitHub. Under **Danger Zone**, choose **Delete this repository** and confirm the repository name. The issue goes with it. Delete your local copy of `checkdesk` to remove the files and virtual environment.
