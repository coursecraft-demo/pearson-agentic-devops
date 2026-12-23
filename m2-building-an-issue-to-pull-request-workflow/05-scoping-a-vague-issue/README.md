# Scoping a vague issue

## What this demo shows

You'll take a one-line bug report on GitHub, find the bug behind it, and rewrite the issue so a coding agent knows what to
fix, which files to leave alone, and how to prove the fix works.

## What you need

- Git 2.31 or later
- GitHub CLI (`gh`) 2.3 or later
- Python 3.15 or later
- pytest 9.2 or later, which you'll install during setup
- A current web browser
- A GitHub account. A free one works.

Nothing here costs money. You won't start the coding agent, so you don't need an Anthropic API key.

The commands are for a macOS or Linux terminal. On Windows, run them in Windows Subsystem for Linux (WSL).

## Set up

You'll make your own private copy of `checkdesk`, a small ticket-triage service, and open the vague issue in it.

1. Copy the whole `files/checkdesk` folder to a place you can edit, and open a terminal in your copy. The folder includes
   a hidden `.github` folder, which holds the workflow that runs Claude Code Action.

2. Sign in to GitHub. Choose **HTTPS**, and answer yes when it offers to authenticate Git. The `workflow` scope lets you
   push the workflow file.

   ```bash
   gh auth login --hostname github.com --web --scopes workflow
   ```

3. If you've never used Git on this computer, tell it who you are:

   ```bash
   git config --global user.name "<your name>"
   git config --global user.email "<your email>"
   ```

4. Commit the files:

   ```bash
   git init --initial-branch main
   git add --all
   git commit -m "Initial commit"
   ```

5. Create a private repository in your account and push the files to it:

   ```bash
   gh repo create checkdesk --private --source=. --remote=origin --push
   ```

6. Install pytest in a virtual environment. Keep this terminal open, because `pytest` only works where the environment is
   active.

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install "pytest>=9.2,<10"
   ```

7. Open your `checkdesk` repository on GitHub, go to **Issues**, and create an issue with this title:

   ```text
   Fix the login error
   ```

   Give it this description:

   ```text
   Users hit an error on login.
   ```

   The **Actions** tab may list a skipped run for the new issue. That's expected, because the issue doesn't mention
   `@claude`.

## Steps

1. On the **Issues** tab, open **Fix the login error**. The body is one sentence. It doesn't say what's broken, which files
   to change, or how to prove a fix.

2. In your terminal, find the login code:

   ```bash
   ls src/auth src/routes tests
   ```

   You should see `login.py` and `session.py` in `src/auth`, `tickets.py` in `src/routes`, and `test_login.py` in `tests`.

3. Read the login code:

   ```bash
   cat src/auth/login.py
   ```

   `normalize_email` splits the email at the `@` sign and needs two parts. A blank email has no `@`, so login crashes with
   a `ValueError`. A missing password gets a proper message, "Password is required".

4. Run the login tests:

   ```bash
   pytest tests/test_login.py
   ```

   You should see `collected 2 items` and `2 passed`. Neither test tries a blank email, so passing tests can't prove a fix
   yet.

5. Back on the GitHub issue, click the pencil beside the title, replace the title with this one, and click **Save**:

   ```text
   Return validation message for blank email on login
   ```

   The heading changes, and the timeline shows that you changed the title.

6. Open the `...` menu at the top right of the issue body and click **Edit**. Replace the old sentence with a goal, which
   says what's wrong and what login should do instead:

   ```markdown
   ## Goal

   A blank or whitespace-only email at login raises an unhandled `ValueError` in `src/auth/login.py`. Return the error "Email is required" instead.
   ```

7. Leave a blank line, then add the files the agent may change and the ones it has to leave alone:

   ```markdown
   ## Boundaries

   - Change only `src/auth/login.py` and `tests/test_login.py`.
   - Leave `src/auth/session.py`, `src/routes/tickets.py`, and every configuration file unchanged.
   ```

8. Leave another blank line, then add what has to be true before the work counts as done:

   ```markdown
   ## Acceptance checks

   - [ ] A blank or whitespace-only email returns "Email is required".
   - [ ] A new test in `tests/test_login.py` tries a blank email.
   - [ ] `pytest tests/test_login.py` passes.
   ```

   If you type the lists instead of pasting them, GitHub starts each new list line for you, so type the `-` or `- [ ]` only
   once per list.

9. Click **Save** under the editor and read the finished issue. You should see all three sections, with each acceptance
   check as a box to tick.

Saving doesn't start the agent, because the workflow ignores issue edits. Don't add a comment that mentions `@claude` here.
That would start a run, and the run would fail without an API key.

## Clean up

1. Delete the repository. On GitHub, open `checkdesk`, go to **Settings**, scroll to **Danger Zone**, and click
   **Delete this repository**. The issue goes with it.
2. Delete your copy of the `checkdesk` folder. The virtual environment is inside it, so pytest goes too.
