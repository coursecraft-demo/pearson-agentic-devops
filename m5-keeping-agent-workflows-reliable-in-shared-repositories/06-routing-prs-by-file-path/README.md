# Routing PRs by file path

## What this demo shows

You'll add a CODEOWNERS file, GitHub's list of who reviews each folder. Then you'll give Claude Code an issue that needs
changes in two of those folders, and see GitHub ask both teams to review the new pull request.

## What you need

- Git 2.31 or later
- GitHub CLI 2.32 or later
- A current web browser
- A GitHub account and a free GitHub organization, which you'll make during setup. The repository has to be public, because
  GitHub's free plan reads CODEOWNERS only in public repositories. Runs on GitHub's standard runners are free there.
- A Claude Console account with API credit, and an API key you create at <https://platform.claude.com>. Anthropic charges
  for the tokens Claude reads and writes in each run.

You don't need Python. Claude's work happens on GitHub's runner, not on your computer.

## Set up

You'll make your own `ledger-api` repository, a small Python service that two teams share. Follow these in order, and put
your organization's name wherever you see `<your organization>`.

### 1. Make the organization

On GitHub, click your profile picture, then **Settings**, then **Organizations**, then **New organization**. Choose the free
plan and follow the prompts. Use a new organization, so you can delete it when you're done.

### 2. Copy the project

Copy the whole `files/ledger-api` folder to a place you can edit, outside the folder you downloaded. It includes a
`.github` folder, which holds the workflow that runs Claude Code, and a `.gitignore` file. Your computer may hide both
because their names start with a dot.

### 3. Push it to GitHub

Open a terminal in your copy of the `ledger-api` folder, and run every command in the rest of the setup there. Sign in to
GitHub first. The extra scopes let you push the workflow file and set up your organization's teams:

```shell
gh auth login --hostname github.com --web --scopes workflow,admin:org
```

Choose **HTTPS** as the protocol for Git, and answer yes when it asks whether to authenticate Git with your GitHub
credentials.

If you've never used Git on this computer, tell it who you are:

```shell
git config --global user.name "<your name>"
git config --global user.email "<your email>"
```

Commit the files:

```shell
git init --initial-branch main
git add --all
git commit -m "Initial ledger-api service and Claude workflow"
```

Create the public repository in your organization and push to it:

```shell
gh repo create <your organization>/ledger-api --public --source=. --remote=origin --push
```

You should see `ledger-api` in your organization on GitHub, with the project's files on `main`.

### 4. Let GitHub Actions open pull requests

A new organization doesn't let workflows open pull requests. Turn that on for the organization, then for the repository:

```shell
gh api --method PUT orgs/<your organization>/actions/permissions/workflow -f default_workflow_permissions=write -F can_approve_pull_request_reviews=true
gh api --method PUT repos/<your organization>/ledger-api/actions/permissions/workflow -f default_workflow_permissions=write -F can_approve_pull_request_reviews=true
```

Neither command prints anything when it works.

### 5. Make the two teams

Create a `handlers` team and a `config` team. You join each one automatically because you created it:

```shell
gh api --method POST orgs/<your organization>/teams -f name=handlers -f privacy=closed --silent
gh api --method POST orgs/<your organization>/teams -f name=config -f privacy=closed --silent
```

`closed` means everyone in the organization can see the team. GitHub only accepts a team as a code owner when the team is
visible and has write access to the repository, so give both teams write access (GitHub's API calls it `push`):

```shell
gh api --method PUT orgs/<your organization>/teams/handlers/repos/<your organization>/ledger-api -f permission=push
gh api --method PUT orgs/<your organization>/teams/config/repos/<your organization>/ledger-api -f permission=push
```

On GitHub, your organization's **Teams** tab should now list both teams.

### 6. Store your API key

Run this, and paste your API key when it asks for the secret:

```shell
gh secret set ANTHROPIC_API_KEY
```

### 7. Open the earlier pull request

The demo starts with a pull request the agent opened before anyone set up reviewers. You'll stand in for the agent and open
that one yourself. Start a branch:

```shell
git switch -c claude/issue-timeout-default
```

The `files/ledger-api-claude-issue-timeout-default` folder holds the project with the agent's change in it: a request
timeout of 15 seconds instead of 10, and a function that reads it. Copy these two files from there to the same paths in
your copy of `ledger-api`, replacing the ones you have:

- `config/settings.json`
- `src/handlers/ledger.py`

Commit the change, push the branch, and open the pull request:

```shell
git commit --all -m "Expose request timeout helper and raise default to 15s"
git push --set-upstream origin claude/issue-timeout-default
gh pr create --base main --title "Raise request timeout to 15 seconds" --body 'Updated default `request_timeout_seconds` in `config/settings.json` from 10 to 15 and added `get_request_timeout()` in `src/handlers/ledger.py`.'
```

The last command prints the pull request's address.

### 8. Open the issue

On GitHub, open your `ledger-api` repository, go to **Issues**, and start a new issue. Give it this title:

```text
Add default currency helper and switch default to EUR
```

Paste this as the description, then create the issue:

```markdown
Please update `config/settings.json` to change `default_currency` from `USD` to `EUR`, and add a `get_default_currency()` helper function in `src/handlers/ledger.py` that reads `default_currency` from `load_settings()`. Add a brief test in `tests/test_ledger.py`.
```

## Steps

Everything from here happens in your browser. Your team names start with your own organization's name, and your issue and
pull request numbers may differ from the video's.

1. In your `ledger-api` repository, click **Pull requests**, then **Raise request timeout to 15 seconds**. Under
   **Reviewers**, you should see `No reviews`.

2. Click **Files changed**. The pull request changes `config/settings.json` and `src/handlers/ledger.py`, so it touches both
   teams' folders, but GitHub didn't ask either team.

3. Click **Code** to go back to the repository's files. Make sure you're on the `main` branch, because GitHub reads
   CODEOWNERS from the branch a pull request merges into. Click the **+** button beside **Code**, then **Create new file**.

4. Type this as the file name. GitHub turns `.github` into a folder as you type:

   ```text
   .github/CODEOWNERS
   ```

5. Paste these lines into the file, with your organization's name in each one:

   ```text
   /src/handlers/ @<your organization>/handlers
   /config/ @<your organization>/config
   /.github/workflows/ @<your organization>/handlers
   ```

   Each line pairs a folder with the team that reviews changes to it.

6. Click **Commit changes...**. Keep **Commit directly to the main branch** selected, and click **Commit changes**. GitHub
   opens the `.github` folder with `CODEOWNERS` in it.

7. Click **CODEOWNERS**. You should see `This CODEOWNERS file is valid.` above the file. If GitHub lists an error instead,
   check the organization's name on that line, and check that the team has write access.

8. Click **Issues**, then **Add default currency helper and switch default to EUR**. Type this in the comment box, and click
   **Comment**:

   ```text
   @claude please handle this issue.
   ```

   Your comment starts the `Claude` workflow, which hands the issue to Claude Code and then opens a pull request. Nothing in
   the comment or the workflow names a reviewer.

9. Scroll back to the top of the issue and wait. When the workflow finishes, a link to the new pull request shows up under
   the issue's title. If no link shows up after a few minutes, open the **Actions** tab to see where the run stopped.

10. Click the link. You should see `config` and `handlers` under **Reviewers**, each with a shield that marks a code owner.
    GitHub asked both teams because Claude changed files in both folders. The new test adds no reviewer, because no line in
    CODEOWNERS covers the `tests` folder.

Claude writes the change fresh on each run, so your code may not match the video exactly.

## Clean up

1. Delete the organization, which also deletes the repository, both teams, and the stored secret. On GitHub, open the
   organization's **Settings**, scroll to **Danger zone**, and click **Delete this organization**. You can't undo this, so
   check that you're in the organization you made for this demo.
2. Delete the API key in the Claude Console if you made it only for this demo. Deleting the organization doesn't cancel the
   key.
3. Take the extra organization permission back from the GitHub CLI:

   ```shell
   gh auth refresh --hostname github.com --remove-scopes admin:org
   ```

4. Delete your copy of the `ledger-api` folder from your computer.
