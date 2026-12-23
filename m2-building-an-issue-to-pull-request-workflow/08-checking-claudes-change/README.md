# Checking Claude's change

## What this demo shows

You'll check a pull request that Claude, Anthropic's coding agent, wrote from a GitHub issue. You compare its changed files and its code with what the issue asked for, then run the tests yourself before you trust it.

## What you need

- Git 2.31 or later
- GitHub CLI (`gh`) 2.102 or later
- Python 3.15 or later
- A web browser, such as Google Chrome 157 or later
- A GitHub account. Claude's run uses GitHub Actions minutes, which GitHub counts against your plan in a private repository.
- A Claude Console account with billing set up, and an API key from <https://platform.claude.com/settings/keys>. Anthropic charges you for the tokens Claude uses while it works on the issue.

## Set up

These steps give you your own copy of `checkdesk`, a small ticket-triage service with a login bug, and have Claude fix it.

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

4. Create a private repository on GitHub and push the project to it. If you already have a `checkdesk` repository there, delete or rename it first:

   ```shell
   gh repo create checkdesk --private --source . --push
   ```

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

6. Open <https://github.com/apps/claude>, select **Install**, and give the app access to your `checkdesk` repository. If the app is already on your account, select **Configure** instead and make sure `checkdesk` is covered.

7. Save your API key as a repository secret. Paste `<your API key>` when the command asks for it:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

8. Open your repository's **Actions** tab on GitHub. If it shows **Enable Actions on this repository**, select it.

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

    Claude answers with a comment of its own and updates it as it works. Wait until it says "Claude finished", which usually takes a minute or two.

11. Select **Create PR** in Claude's comment, then select **Create pull request**. Leave the pull request open.

## Steps

Claude writes a new fix each time, so your code and your number of tests can differ from the video. Your issue and pull request numbers will be lower too, because your repository is new.

1. Open the issue and read its three sections: the goal, the boundaries and the acceptance checks. They're what you'll hold the pull request to.

2. Select the linked pull request at the top of the issue. You should see it marked **Open**, with "Fixes" and your issue's number in the description.

3. Select **Files changed**, then open the file list with the icon at the left of the toolbar. You should see only the two files the boundaries allow:

   ```text
   src/auth/login.py
   tests/test_login.py
   ```

4. Close the list and read the change to `src/auth/login.py`. Look for a check that runs before `normalize_email` and returns "Email is required" for an email that's blank or only spaces.

5. Read the change to `tests/test_login.py`. You should see at least one new test that tries a blank email and expects "Email is required".

6. Go back to the terminal in your `checkdesk` folder and switch to Claude's branch. The number is in the pull request's title and web address:

   ```shell
   gh pr checkout <your pull request number>
   ```

   You should see Git switch to a branch whose name starts with `claude/issue-`.

7. Run the test command from the issue:

   ```shell
   pytest tests/test_login.py
   ```

   You should see every test pass: the two that were there already, plus the ones Claude added. In the video that's `4 passed`.

If the file list, the code and the tests all match the issue, you have evidence for trusting the pull request. If one doesn't, the change isn't done, even though Claude's run finished.

## Clean up

1. Delete the GitHub repository. Its issue, pull request and API key secret go with it:

   ```shell
   gh auth refresh --hostname github.com --scopes delete_repo
   gh repo delete <your GitHub username>/checkdesk
   ```

2. If you don't use the Claude app on another repository, open <https://github.com/settings/installations>, select **Configure** next to Claude, and uninstall it.

3. If you made an API key for this demo, delete it at <https://platform.claude.com/settings/keys>.
