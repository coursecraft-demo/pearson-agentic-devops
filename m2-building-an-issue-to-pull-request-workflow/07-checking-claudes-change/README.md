# Checking Claude's change

## What this demo shows

You'll check a pull request from a run by Claude, Anthropic's coding agent, on a GitHub issue. You compare the pull request's changed files and code with what you asked for in the issue, then run the tests yourself before you trust the change.

## What you need

- Git 2.31 or later
- GitHub CLI (`gh`) 2.102 or later
- Python 3.15 or later
- pytest 9.2 or later in the 9.x series (installed below)
- A web browser, such as Google Chrome 157 or later
- A GitHub account. Claude's run uses GitHub Actions minutes, which GitHub counts against your plan in a private repository.
- A Claude Console account with billing set up, and an API key from <https://platform.claude.com/settings/keys>. Anthropic charges you for the tokens Claude uses while Claude works on the issue.

## Set up

These steps give you your own copy of `checkdesk`, a small ticket-triage service with a login bug, and have Claude fix the bug.

1. Copy the whole `files/checkdesk` folder, including its hidden `.github` folder, to a place you can edit. Open a terminal in your copy.

2. Sign in to GitHub from the terminal. The `workflow` scope lets you push the workflow file that runs Claude:

   ```shell
   gh auth login --hostname github.com --git-protocol https --web --scopes workflow
   ```

3. Put the project in a Git repository. If you've never used Git on this computer, run the two `git config` lines first:

   ```shell
   git config --global user.name "<your name>"
   git config --global user.email "<your email>"
   ```

   ```shell
   git init --initial-branch main
   git add .
   git commit -m "Initial commit"
   ```

4. Pick an unused name such as `checkdesk-practice` for a new private repository under your own GitHub account. Replace the placeholder with that name and push your copy of the project.

   ```shell
   gh repo create "<your practice repository>" --private --source . --push
   ```

   GitHub CLI prints the URL of the new repository. Use that repository for the rest of the demo.

5. Install pytest in a virtual environment next to the project folder. In macOS or Linux:

   ```shell
   python3 -m venv ../checkdesk-venv
   source ../checkdesk-venv/bin/activate
   python -m pip install "pytest>=9.2,<10"
   ```

   In PowerShell on Windows:

   ```powershell
   python -m venv ..\checkdesk-venv
   ..\checkdesk-venv\Scripts\Activate.ps1
   python -m pip install "pytest>=9.2,<10"
   ```

6. Open <https://github.com/apps/claude> and select **Install**. Choose **Only select repositories** and select your practice repository. If the app is already installed, select **Configure** and check that Claude has access to your practice repository.

7. Save your API key as a repository secret. Paste `<your API key>` when prompted:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

8. Open your repository's **Actions** tab on GitHub. If the **Actions** tab shows **Enable Actions on this repository**, select that button.

9. On the **Issues** tab, create an issue with this title:

   ```text
   Return validation message for blank email on login
   ```

   And this description:

   ```markdown
   ## Goal

   A blank or whitespace-only email at login raises an unhandled `ValueError` in `src/auth/login.py`. Return the error "Email is required" instead.

   ## Boundaries

   - Change only `src/auth/login.py` and `tests/test_login.py`.
   - Leave `src/auth/session.py`, `src/routes/tickets.py`, and every configuration file unchanged.

   ## Acceptance checks

   - [ ] A blank or whitespace-only email returns "Email is required".
   - [ ] A new test in `tests/test_login.py` tries a blank email.
   - [ ] `pytest tests/test_login.py` passes.
   ```

10. Add this comment to the issue:

    ```text
    @claude Please fix this issue.
    ```

    Claude updates its comment as the workflow runs. Wait for "Claude finished" and a **Create PR** link.

11. Select **Create PR** in Claude's comment, then select **Create pull request**. Leave the pull request open.

## Steps

Your pull request may have different code or a different test count. Use the issue and pull request numbers GitHub assigned in your practice repository.

1. Open the issue and read the issue's three sections: the goal, the boundaries, and the acceptance checks. You'll hold the pull request to those three sections.

2. Select the linked pull request at the top of the issue. You should see the pull request marked **Open**, with "Fixes" and your issue's number in the description. Look for the fix and the tests in the description. In the demo, pull request #13 describes the blank-email fix and two new tests, one for an empty email and one for an email made up only of spaces, and shows no test results.

3. Select **Files changed**, then open the file list with the icon at the left of the toolbar. You should see only the two files allowed under **Boundaries**:

   ```text
   src/auth/login.py
   tests/test_login.py
   ```

4. Close the list and read the change to `src/auth/login.py`. Look for a check that runs before `normalize_email` and returns `{"ok": False, "error": "Email is required"}` for an email that's blank or only spaces.

5. Read the change to `tests/test_login.py`. You should see at least one new test that sends a blank email with a nonempty password and expects `"Email is required"`. In the demo, Claude added two tests: one for `""` and one for `"   "`.

6. In the terminal, from your copy of `checkdesk`, check out Claude's branch. The demo uses `gh pr checkout 13`. Replace the placeholder with the number from your pull request's title or URL.

   ```shell
   gh pr checkout <your pull request number>
   ```

   You should see Git switch to a branch whose name starts with `claude/issue-` and track the remote branch.

   With `checkdesk-venv` active, run the test command from the issue:

   ```shell
   pytest tests/test_login.py
   ```

   The demo shows `4 passed` in the local terminal only, covering the two original tests and the two tests Claude added. In your run, check that all the tests pass. If a reviewer needs a result that names the blank-email test, rerun pytest on the same branch:

   ```shell
   pytest -v tests/test_login.py
   ```

   Copy the line that names the blank-email test and shows `PASSED` into a comment on the pull request.

If the file list, the code, and the tests all match the issue, you have evidence for trusting the pull request. If one of those checks doesn't match, the change isn't done, even though Claude's run finished.

## Clean up

1. Delete the practice repository you created. GitHub removes the issue, pull request, and repository secret with the repository.

   ```shell
   gh auth refresh --hostname github.com --scopes delete_repo
   ```

   ```shell
   gh repo delete "<your GitHub username>/<your practice repository>"
   ```

   Check the owner and repository name in the confirmation prompt.

2. If you installed the Claude GitHub App just for the demo, open <https://github.com/settings/installations>, select **Configure** next to Claude, and uninstall the app.

3. If you made an API key for this demo, delete that key at <https://platform.claude.com/settings/keys>.
