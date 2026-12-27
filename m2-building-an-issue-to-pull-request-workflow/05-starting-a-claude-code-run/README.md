# Starting a Claude Code run

## What this demo shows

You'll ask Claude Code to fix a login bug on a GitHub issue and follow the run in Actions until you see which step is
still running.

## What you need

- Git 2.31 or later, GitHub CLI (`gh`) 2.16 or later, Bash 3.2 or later, and Google Chrome 157 or later.
- A GitHub account. Time on a GitHub-hosted runner in your private repository counts against your plan's included
  compute usage. GitHub can charge for time beyond that allowance. [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions).
- A [Claude Console](https://platform.claude.com) account with API credit and an API key. Anthropic charges for the
  tokens Claude reads and writes during a run. [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing).

## Set up

1. Copy `files/checkdesk` to a place you can edit, including the hidden `.github` folder. Open a terminal in your copy.
2. Sign in to GitHub, choose **HTTPS**, and accept the offer to authenticate Git. The `workflow` scope lets you push
   `.github/workflows/claude.yml` later.

   ```bash
   gh auth login --hostname github.com --web --scopes workflow
   ```

3. If Git asks for your name and email when you commit, set them for this repository with
   `git config user.name "<your name>"` and `git config user.email "<your email>"`, then retry the commit. Commit the
   service files first so no workflow runs when you create the issues.

   ```bash
   git init --initial-branch main
   git add README.md pyproject.toml src tests
   git commit -m "Initial commit"
   ```

4. Create a fresh private repository and push `main`. If you already use `checkdesk-claude-run`, pick a new name.

   ```bash
   gh repo create checkdesk-claude-run --private --source=. --remote=origin --push
   ```

5. Run the following once from the same folder. The loop creates issues #1 through #11 in order, titled
   `Triage backlog item 1` through `Triage backlog item 11`. Each has the same body, `Placeholder.`
   GitHub should show all eleven issues closed as **Not planned**.

   ```bash
   for number in {1..11}; do
     issue_url=$(gh issue create --title "Triage backlog item $number" --body 'Placeholder.') || break
     gh issue close "$issue_url" --reason 'not planned' || break
     sleep 1
   done
   ```

   If the loop stops early, finish creating and closing the missing backlog issues in GitHub before opening issue #12.

6. In the new repository's **Issues** tab, create an issue titled **Return validation message for blank email on login**
   with this body. Leave issue #12 open with an empty timeline.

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

7. Install the [Claude GitHub App](https://github.com/apps/claude) on your account. Choose **Only select repositories**
   and pick the new repository. If Claude is already installed, use **Configure** to add the new repository.
8. Store your Claude API key as a repository secret. Paste the key at the prompt.

   ```bash
   gh secret set ANTHROPIC_API_KEY
   ```

9. Wait until issue #12 has been open for at least 30 seconds, then add the workflow to `main`. Pushing sooner can
   leave a skipped run from the newly opened issue.

   ```bash
   git add .github/workflows/claude.yml
   git commit -m "Add the Claude Code workflow"
   git push origin main
   ```

10. Open **Actions**. If GitHub shows **Enable Actions on this repository**, click it. You should see the
    `Claude Code` workflow with no runs yet.

## Steps

1. Open issue #12, enter the following in the comment box, and click **Comment**.

   ```text
   @claude Please fix this issue.
   ```

   Within about a minute, look for Claude's reply saying **Claude Code is working…** with a **View job run** link.
   Move through the next steps as soon as the reply appears, while the job is still running.
2. Open **Actions**. Look for the run named after your issue with your username and an in-progress spinner. GitHub
   may also show a skipped run from `claude[bot]`, whose reply lacks the `@claude` mention.
3. Open the run you started. GitHub shows that your comment on #12 triggered the run. The status is **In progress**
   and the `claude` job is still running.
4. Under **All jobs**, click `claude`. GitHub opens the live log at **Run Claude Code**.
5. Click **Run Claude Code** to collapse the log. **Set up job** and **Checkout repository** have check marks, and
   the timer on **Run Claude Code** counts up. If the timer has already stopped, the steps still show the job's result.

## Clean up

1. In your new repository, open **Settings**, scroll to **Danger Zone**, and click **Delete this repository**.
2. If you made the API key for this demo, delete the key in the [Claude Console](https://platform.claude.com).
3. If you installed the Claude GitHub App for this demo and use it nowhere else, uninstall the app from
   [your GitHub app installations](https://github.com/settings/installations).
4. Delete your local copy of `checkdesk`.
