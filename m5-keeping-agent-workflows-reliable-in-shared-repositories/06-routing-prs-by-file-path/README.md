# Routing PRs by file path

## What this demo shows

You'll pair folder paths with teams in a `CODEOWNERS` file on a repository's `main` branch, then run the same coding-agent request before and after committing the rules. Without `CODEOWNERS`, GitHub requests no team reviews on the pull request; with `CODEOWNERS` on `main`, GitHub requests reviews from the teams whose rules match the changed paths when the pull request opens ready for review.

## What you need

- Git 2.31 or later
- GitHub CLI 2.40 or later
- A current web browser (such as Google Chrome)
- A GitHub account and a free GitHub organization that you create during setup. The repository must be public, because GitHub's free plan reads `CODEOWNERS` only in public repositories. Standard GitHub-hosted runners are free for public repositories.
- A Claude Console account with API credit and an API key created at <https://platform.claude.com>. Anthropic charges for the tokens Claude reads and writes on each workflow run.

You don't need Python on your computer. The workflow runs the tests on GitHub's runner.

## Set up

You'll create `ledger-api-owners-fixture`, a demo copy of `ledger-api` (a small Python service that records ledger entries). Replace `<your organization>` and `<your GitHub username>` with your own values throughout.

### 1. Make the organization

On GitHub, click your profile picture, then **Settings**, **Organizations**, and **New organization**. Choose the free plan and follow the prompts. Using a new organization makes cleanup straightforward when you finish.

### 2. Copy the project and fill in your username

Copy `files/ledger-api-owners-fixture` to a folder you can edit, outside the folder you downloaded. The folder holds `.github/workflows/claude.yml`, `config/settings.json`, `src/handlers/ledger.py`, and `tests/test_ledger.py`. Your file browser may hide `.github` because the name starts with a dot.

Open `.github/workflows/claude.yml` in a text editor and replace both `<your GitHub username>` placeholders with your GitHub username so the workflow accepts comments from your GitHub account.

### 3. Push the project to GitHub

Open a terminal inside your copy of `ledger-api-owners-fixture` and run the remaining setup commands there. Sign in to GitHub first so GitHub CLI can push workflows and manage organization teams:

```shell
gh auth login --hostname github.com --web --scopes workflow,admin:org
```

Choose **HTTPS** as the Git protocol, and answer yes when asked to authenticate Git with your GitHub credentials.

If you haven't set a Git identity on your computer, add your name and email:

```shell
git config --global user.name "<your name>"
git config --global user.email "<your email>"
```

Initialize the repository on `main` and commit the starting files:

```shell
git init --initial-branch main
git add --all
git commit -m "Prepare the ledger service and currency workflow"
```

Create the public repository in your organization and push `main`:

```shell
gh repo create <your organization>/ledger-api-owners-fixture --public --source=. --remote=origin --push
```

You should see `ledger-api-owners-fixture` in your organization on GitHub with `.github`, `config`, `src`, and `tests` on `main`, and no `CODEOWNERS` file yet.

### 4. Let GitHub Actions open pull requests

New organizations block workflows from opening pull requests by default. Turn pull request creation on for both the organization and the repository:

```shell
gh api --method PUT orgs/<your organization>/actions/permissions/workflow -f default_workflow_permissions=write -F can_approve_pull_request_reviews=true
gh api --method PUT repos/<your organization>/ledger-api-owners-fixture/actions/permissions/workflow -f default_workflow_permissions=write -F can_approve_pull_request_reviews=true
```

Neither command prints output when the request succeeds.

### 5. Create the two teams

Create `handlers` and `config` teams in your organization (GitHub adds your user account to each team you create):

```shell
gh api --method POST orgs/<your organization>/teams -f name=handlers -f privacy=closed --silent
gh api --method POST orgs/<your organization>/teams -f name=config -f privacy=closed --silent
```

GitHub accepts a team as a code owner only when the team is visible (`closed`, so organization members can see the team) and has write access (`push`) to the repository. Grant write access to both teams:

```shell
gh api --method PUT orgs/<your organization>/teams/handlers/repos/<your organization>/ledger-api-owners-fixture -f permission=push
gh api --method PUT orgs/<your organization>/teams/config/repos/<your organization>/ledger-api-owners-fixture -f permission=push
```

Your organization's **Teams** tab should now list both `handlers` and `config`.

### 6. Store your Anthropic API key

Save your Anthropic API key as a repository secret, pasting the key when prompted:

```shell
gh secret set ANTHROPIC_API_KEY
```

### 7. Open two identical issues

The workflow triggers only on issue `#1` and issue `#2`. Run both commands below in your empty issue tracker so `#1` and `#2` hold identical titles and bodies with no comments (or create both issues in GitHub under **Issues** > **New issue** using the exact same title and body):

```shell
gh issue create --title "Add default currency helper and switch default to EUR" --body 'Please update `config/settings.json` to change `default_currency` from USD to EUR, and add a `get_default_currency()` helper in `src/handlers/ledger.py` that reads `default_currency` from `load_settings()`. Add a brief test in `tests/test_ledger.py`.'
gh issue create --title "Add default currency helper and switch default to EUR" --body 'Please update `config/settings.json` to change `default_currency` from USD to EUR, and add a `get_default_currency()` helper in `src/handlers/ledger.py` that reads `default_currency` from `load_settings()`. Add a brief test in `tests/test_ledger.py`.'
```

On GitHub, the **Issues** tab should list `#2` above `#1` with identical titles and zero comments, and the **Pull requests** tab should be empty. Open issue `#1` in your browser to begin.

## Steps

Everything from here happens in your browser. Your pull request numbers may differ from the video, and Claude writes fresh edits on each run.

1. On issue `#1`, scroll to the comment box, enter the comment below, and click **Comment**:

   ```text
   @claude please handle this issue.
   ```

   The comment appears under your GitHub username and triggers the `Claude` workflow in GitHub Actions. The workflow runs Claude Code (`claude-haiku-4-5-20251001` via `anthropics/claude-code-action@v1`), runs the test suite, pushes branch `claude/currency-1`, and opens a ready-for-review pull request against `main` as `github-actions[bot]`.

2. Return to the top of issue `#1` and wait for the workflow run to finish (about a minute). A linked pull request badge appears beside the issue status. If no badge appears after a few minutes, check the **Actions** tab to see where the run stopped.

3. Click the linked pull request badge. The new tab shows an open, ready-for-review pull request by `github-actions[bot]` against `main`. Once the sidebar finishes loading, **Reviewers** shows a manual **Request** suggestion and no requested reviewers.

4. Click **Files changed**. GitHub shows three changed files starting with `config/settings.json`. Scroll down to see the `USD` to `EUR` change in `config/settings.json` together with the `get_default_currency()` edit in `src/handlers/ledger.py`.

5. Leave the first pull request unmerged so the second run starts from the same handler, config, and test files. Click **Conversation**, then click the repository's **Code** tab to return to the file list on `main`.

6. Click the **+** button beside the green **Code** button, then click **Create new file**. Enter this path in the filename field:

   ```text
   .github/CODEOWNERS
   ```

   GitHub shows `.github` as the parent folder, `CODEOWNERS` as the filename, and turns on the **Commit changes...** button.

7. Click line 1 of the editor and enter these three rules, replacing `<your organization>` with your organization's name:

   ```text
   /src/handlers/ @<your organization>/handlers
   /config/ @<your organization>/config
   /.github/workflows/ @<your organization>/handlers
   ```

   The `handlers` team covers `src/handlers/` and `.github/workflows/`, and the `config` team covers `config/`.

8. Click **Commit changes...**, keep **Commit directly to the main branch** selected, and click **Commit changes**. GitHub reads `CODEOWNERS` from a pull request's base branch (`main`). The `.github/` listing on `main` now shows `CODEOWNERS`.

9. Click **CODEOWNERS**. You should see a green `This CODEOWNERS file is valid.` banner above the three committed rules. If GitHub lists an error, check the organization name on each line and verify that both teams stay `closed` with write access.

10. Click **Issues** to see both identical issues (`#2` above `#1`), then click the title on row `#2`.

11. Scroll to the comment box, enter the same comment, and click **Comment**:

    ```text
    @claude please handle this issue.
    ```

    The comment triggers the same `Claude` workflow against the unchanged code on `main`, now with `.github/CODEOWNERS` committed on `main`.

12. Return to the top of issue `#2` and wait for the second workflow run to finish. A second linked pull request badge appears beside the status of issue `#2`.

13. Click the second linked pull request badge. The new tab shows another ready-for-review pull request by `github-actions[bot]` against `main`. Under **Reviewers**, GitHub lists `config` and `handlers`, each with a Code Owner shield icon. A shield marks a team GitHub asked for review; teammates still decide whether to review.

14. Click **Files changed** and scroll down to see the `USD` to `EUR` change in `config/settings.json` and the start of `get_default_currency()` in `src/handlers/ledger.py`. Both file paths show a Code Owner shield, while `tests/test_ledger.py` adds no reviewer because no rule in `CODEOWNERS` covers `tests/`.

## Clean up

1. Delete the GitHub organization you created for the demo, which removes `ledger-api-owners-fixture`, both teams, and the `ANTHROPIC_API_KEY` secret. Open the organization's **Settings**, scroll to **Danger zone**, and click **Delete this organization**. Confirm the organization name before deleting, because deletion can't be undone.
2. Delete the API key in Claude Console at <https://platform.claude.com> if you created the key only for the demo. Deleting the GitHub organization doesn't cancel the API key.
3. Remove the extra permissions from GitHub CLI:

   ```shell
   gh auth refresh --hostname github.com --remove-scopes admin:org,workflow
   ```

4. Delete your local copy of `ledger-api-owners-fixture` from your computer.
