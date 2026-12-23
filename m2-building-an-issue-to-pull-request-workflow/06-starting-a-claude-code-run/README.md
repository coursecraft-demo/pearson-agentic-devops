# Starting a Claude Code run

## What this demo shows

You'll ask Claude Code to fix a small bug by commenting on a GitHub issue. Then you'll follow the run in the Actions tab,
down to the step that's still working, so you know Claude Code really started.

## What you need

- Git 2.31 or later
- GitHub CLI (`gh`) 2.3 or later
- A current web browser
- A GitHub account. The repository you'll make is private, so each run's time on a GitHub-hosted runner counts against
  the GitHub Actions compute usage your plan includes. Past that, GitHub bills your payment method, or blocks more runs
  if you haven't added one.
- A Claude Console account with API credit, and an API key you create at <https://platform.claude.com>. Anthropic charges
  for the tokens Claude reads and writes in each run.

## Set up

You'll make your own private copy of `checkdesk`, a small ticket-triage service whose login code has a bug. Follow these
in order. The issue goes in before the workflow, so the Actions tab is empty when you start.

1. Copy the whole `files/checkdesk` folder to a place you can edit, and open a terminal in your copy. The folder includes
   a hidden `.github` folder, which holds the workflow that runs Claude Code.

2. Sign in to GitHub. Choose **HTTPS**, and answer yes when it offers to authenticate Git. The `workflow` scope lets you
   push the workflow file later.

   ```bash
   gh auth login --hostname github.com --web --scopes workflow
   ```

3. If you've never used Git on this computer, tell it who you are:

   ```bash
   git config --global user.name "<your name>"
   git config --global user.email "<your email>"
   ```

4. Commit everything except the workflow:

   ```bash
   git init --initial-branch main
   git add README.md pyproject.toml src tests
   git commit -m "Initial commit"
   ```

5. Create a private repository in your account and push the commit to it:

   ```bash
   gh repo create checkdesk --private --source=. --remote=origin --push
   ```

6. Open your `checkdesk` repository on GitHub, go to **Issues**, and start a new issue with this title:

   ```text
   Return validation message for blank email on login
   ```

   Paste this as the description, then create the issue. It gets number 1 in your repository, where the demo's issue is
   number 12.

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

7. Open <https://github.com/apps/claude> and install the Claude GitHub App on your own account. Choose **Only select
   repositories** and pick `checkdesk`. If you already have the app, click **Configure** instead and make sure it covers
   `checkdesk`.

8. Back in your terminal, store your API key as a repository secret. Paste the key when it asks for the secret:

   ```bash
   gh secret set ANTHROPIC_API_KEY
   ```

   You should see a line saying it set the `ANTHROPIC_API_KEY` secret for `<your GitHub username>/checkdesk`.

9. Once the issue has been open for at least 30 seconds, push the workflow. Any sooner, and GitHub can add a skipped run
   for the new issue.

   ```bash
   git add .github/workflows/claude.yml
   git commit -m "Add the Claude Code workflow"
   git push origin main
   ```

10. Open the repository's **Actions** tab. If you see **Enable Actions on this repository**, click it. You should see the
    `Claude Code` workflow listed, with no runs yet.

## Steps

Claude can finish a fix this small in about a minute, so move from one step to the next without a long pause.

1. Open your issue, type this in the comment box, and click **Comment**:

   ```text
   @claude Please fix this issue.
   ```

   Within about a minute, a comment from `claude` says "Claude Code is working…" and links to the run with
   **View job run**. That comment soon changes as Claude works through the fix.

2. Click **Actions** at the top of the repository. You should see a `Claude Code` run named after your issue, created by
   you, with a spinner beside it. You may also see a second run, created by `claude[bot]`. Claude's own comment triggered
   that one, and GitHub skipped it because the comment doesn't mention `@claude`.

3. Click the title of the run you created. The page says you commented on the issue, so you know your comment started this
   run. Its status is **In progress**, and its one job, `claude`, is still running.

4. Click `claude` under **All jobs**. The page opens at the end of the live log, inside the `Run Claude Code` step.

5. Click the `Run Claude Code` heading to fold the log. Now you can see every step. `Set up job` and
   `Checkout repository` have check marks, and the timer on `Run Claude Code` is counting up, so the run is really going.

If `Run Claude Code` already has a check mark, Claude finished before you got there. Add the same comment to the issue
again to start another run, which uses more API credit and Actions compute usage.

## Clean up

1. Delete the repository. On GitHub, open `checkdesk`, go to **Settings**, scroll to **Danger Zone**, and click
   **Delete this repository**. That removes the issue, the runs, and the stored secret too.
2. Delete the API key in the Claude Console if you made it only for this demo. Deleting the repository doesn't cancel the
   key.
3. Uninstall the Claude GitHub App if you don't use it anywhere else. Open <https://github.com/settings/installations>,
   click **Configure** beside Claude, and uninstall it.
4. Delete your copy of the `checkdesk` folder.
