# Creating the pull request

## What this demo shows

You'll follow Claude's work on a GitHub issue until Claude finishes, then create a pull request from the branch Claude
pushed. The issue is a small login fix in `checkdesk`, a service that sorts support tickets.

## What you need

- Git 2.31 or later
- GitHub CLI 2.3 or later
- A web browser
- A GitHub account. A free one works. Workflow runs in a private repository use the Actions allowance in your GitHub plan,
  and GitHub charges for usage past it.
- A Claude Console account with billing set up, and an API key from <https://platform.claude.com>. Anthropic charges you for
  the tokens Claude uses each time it runs.

You don't need Python, because you won't run `checkdesk` on your computer.

## Set up

This demo starts on GitHub, so you'll make your own `checkdesk` repository, connect Claude to it, and add the issue Claude
works on.

### 1. Copy the project

Copy the whole `files/checkdesk` folder to a place you can edit. It includes a hidden `.github` folder, which holds the
workflow that runs Claude.

### 2. Put it on GitHub

Open a terminal in your copy of `checkdesk` and run the commands in this section and the next one there.

Sign in to GitHub. Choose `GitHub.com` and `HTTPS`, and say yes when it asks to authenticate Git. The `workflow` scope lets
you push the workflow file:

```shell
gh auth login --scopes workflow
```

If you've never used Git on this computer, tell it who you are:

```shell
git config --global user.name "<your name>"
git config --global user.email "<your email>"
```

Commit the files to a `main` branch:

```shell
git init -b main
git add .
git commit -m "Add checkdesk and the Claude Code workflow"
```

Create a private repository in your account and push the files to it. If you still have a `checkdesk` repository from
another demo, delete or rename that one first:

```shell
gh repo create checkdesk --private --source . --push
```

### 3. Connect Claude

1. Go to <https://github.com/apps/claude> and install the Claude GitHub App on your account. Choose **Only select
   repositories** and pick `checkdesk`. If the app is already on your account, choose **Configure** and make sure
   `checkdesk` is covered.
2. Store your API key as a repository secret. Run this command, then paste your key when it asks, so the key stays out
   of your terminal history:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

3. Open the repository on GitHub:

   ```shell
   gh browse
   ```

   Then click the **Actions** tab. If you see **Enable Actions on this repository**, click it. If you see your
   workflow list, Actions is already on.

### 4. Add the issue and start Claude

1. On the repository's **Issues** tab, create a new issue with this title:

   ```text
   Return validation message for blank email on login
   ```

   Paste this in as the description:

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

   In your new repository this is issue #1. In the video it's issue #12.

2. Add this comment to the issue. It starts the Claude Code workflow, so go straight on to the steps:

   ```text
   @claude Please fix this issue.
   ```

## Steps

1. Stay on the issue and scroll down to Claude's comment. It can take up to a minute to show up. It first says
   `Claude Code is working…`, and then a checklist takes that note's place.

2. Wait there until Claude finishes. You don't need to reload the page, because Claude keeps editing the same comment. When
   it's done, every task is ticked and the top line says `Claude finished`, followed by links to the job, to a new branch
   that starts with `claude/issue-1-`, and to `Create PR ➔`. A summary of the change is in the same comment.

3. Click **Create PR ➔** in Claude's comment. GitHub opens the **Open a pull request** form with `main` as the base branch
   and Claude's branch as the compare branch. The title and description are already filled in. The description links
   back to your issue.

4. Read the description, then click **Create pull request** below it. The new pull request opens, marked **Open**, with
   Claude's commit waiting to merge into `main`. Nothing has merged yet, so you can check the change first.

Claude writes the checklist, the summary, and the pull request text fresh on each run, so your wording won't match the video
exactly.

## Clean up

1. Delete the repository, which also removes its issue, pull request, branches, and secret. The first command gives the
   GitHub CLI permission to delete repositories:

   ```shell
   gh auth refresh --scopes delete_repo
   gh repo delete <your GitHub username>/checkdesk
   ```

   Type the repository name when it asks you to confirm.

2. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, choose
   **Configure** next to Claude, and uninstall it.
3. If you made an API key only for this demo, delete it in the Claude Console so nobody can use it.
4. Delete your copy of the `checkdesk` folder.
