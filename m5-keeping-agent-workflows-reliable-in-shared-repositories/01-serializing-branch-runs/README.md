# Serializing branch runs

## What this demo shows

You'll make a coding agent's GitHub Actions workflow take one request at a time on each pull request. First you'll see two
Claude Code runs collide on the same branch. Then you'll add a concurrency group, ask twice again, and watch the second
run wait its turn.

## What you need

- Git 2.31 or later, with your name and email set
- GitHub CLI (`gh`) 2.3 or later
- A current web browser
- A GitHub account. The repository you'll make is private, so its workflow runs use the GitHub Actions minutes in your
  plan, and GitHub charges for usage past them.
- A Claude Console account with API credit, and an API key you create at <https://platform.claude.com>. Anthropic charges
  for the tokens Claude uses. You'll start four runs here, and three of them should use tokens.

You don't need Python. The project's code only gives Claude something to edit.

## Set up

You'll make your own private copy of `ledger-api`, a small Python service that adds up settlement totals. Then you'll open a
pull request and post the first two requests on it. The commands work in any terminal.

### 1. Put the project on GitHub

1. Copy the whole `files/ledger-api-serial` folder to a place you can edit, and open a terminal in your copy. Run the rest
   of the commands there. The folder includes a hidden `.github` folder, which holds the workflow that runs Claude Code
   Action. That workflow turns on `show_full_output`, which puts everything Claude does in the run's log, so you can find
   the rejected push later.

2. Sign in to GitHub. Choose **GitHub.com** and **HTTPS**, and say yes when it asks to authenticate Git. The `workflow`
   scope lets you push the workflow file:

   ```shell
   gh auth login --scopes workflow
   ```

3. Commit the files to a `main` branch:

   ```shell
   git init -b main
   git add --all
   git commit -m "Initial ledger-api service and Claude workflow"
   ```

4. Create the private repository and push to it:

   ```shell
   gh repo create ledger-api-serial --private --source=. --remote=origin --push
   ```

### 2. Connect Claude

1. Open <https://github.com/apps/claude> and install the Claude GitHub App on your account. Choose **Only select
   repositories** and pick `ledger-api-serial`. If you already have the app, click **Configure** and make sure it covers
   `ledger-api-serial`.

2. Store your API key as an Actions secret. Paste the key when the command asks for it:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

### 3. Add the team's old issues

The team had already closed six issues before this pull request. Make them first, so your pull request gets number 7 like
the one in the video. Each issue has the same one-line description:

```shell
gh issue create --title "Add Decimal parsing helper for settlement batches" --body "Historical team issue."
gh issue create --title "Document ledger-api local test command" --body "Historical team issue."
gh issue create --title "Reject missing amount keys in settlement entries" --body "Historical team issue."
gh issue create --title "Add currency symbol formatting helper" --body "Historical team issue."
gh issue create --title "Cover empty settlement entry lists in tests" --body "Historical team issue."
gh issue create --title "Round settlement totals to cents" --body "Historical team issue."
```

Then close them:

```shell
gh issue close 1
gh issue close 2
gh issue close 3
gh issue close 4
gh issue close 5
gh issue close 6
```

### 4. Open the pull request

1. Make a branch:

   ```shell
   git switch -c claude/issue-6
   ```

2. Go to the `files/ledger-api-serial-claude-issue-6` folder you downloaded. Copy its `src` and `tests` folders into your
   copy of `ledger-api-serial`, replacing the ones already there. This version rounds settlement totals to cents and has
   the tests that go with it.

3. Commit the change and push the branch:

   ```shell
   git add --all
   git commit -m "Round settlement totals to cents"
   git push -u origin claude/issue-6
   ```

4. Open the pull request:

   ```shell
   gh pr create --base main --head claude/issue-6 --title "Round settlement totals to cents" --body "Rounds settlement totals to two decimal places using ROUND_HALF_UP. Addresses #6."
   ```

   The command prints the pull request's address, which should end in `/pull/7`.

### 5. Start two runs at once

Open the pull request in two browser tabs. Paste this request into the comment box in the first tab, but don't post it yet:

```text
@claude Add a docstring note on format_settlement_total explaining that negative zero renders as $0.00.
```

Paste this one into the comment box in the second tab:

```text
@claude Add a short inline comment above the rounded.is_zero() check in format_settlement_total explaining why abs() is used.
```

Click **Comment** in the first tab, then right away in the second. You're playing two teammates who ask at the same time.
Open the repository's **Actions** tab and wait until both runs finish, which takes a minute or two.

## Steps

1. On the **Actions** tab, find the two runs you started. Both should be green, with the second one above the first. You'll
   also see gray, skipped runs created by `claude[bot]`. Claude's own comments set those off, and GitHub skipped them
   because the comments don't mention `@claude`.

2. Open the second run, click the `claude` job, and click **Run Claude Code** to expand that step. Type this in
   **Search logs** and press Return:

   ```text
   rejected
   ```

   You should see that GitHub refused the push, because the first run had already changed the branch:

   ```text
   ! [rejected]        HEAD -> claude/issue-6 (fetch first)
   ```

   The run is still green because Claude moved its edit on top of the first run's change and pushed again. Nobody checked
   how the two edits fit together. The timing changes from run to run, so if the word isn't there, search the first run's
   log. If it isn't there either, your two pushes missed each other. Carry on, because the rest works the same way.

3. Go to the **Code** tab, make sure you're on the `main` branch, and open `.github/workflows/claude.yml`. Click the pencil
   icon to edit it. Add these three lines between `runs-on: ubuntu-latest` and `steps:`, with `concurrency:` lined up under
   `runs-on:`:

   ```yaml
       concurrency:
         group: claude-agent-${{ github.event.issue.number }}
         cancel-in-progress: false
   ```

   The job should now start like this:

   ```yaml
   jobs:
     claude:
       if: github.event.issue.pull_request && contains(github.event.comment.body, '@claude')
       runs-on: ubuntu-latest
       concurrency:
         group: claude-agent-${{ github.event.issue.number }}
         cancel-in-progress: false
       steps:
   ```

   GitHub Actions lets one run in a group work at a time. The pull request's number is in the group's name, so each pull
   request gets its own group. `cancel-in-progress: false` lets a run that's already working finish.

4. Click **Commit changes...**, keep **Commit directly to the main branch** selected, and click **Commit changes**. It has
   to be on `main`, because GitHub reads a comment-triggered workflow from the default branch.

5. Reload the pull request in both tabs. Paste this request into the comment box in the first tab:

   ```text
   @claude Add a docstring note on sum_settlement_entries saying it returns a Decimal.
   ```

   And this one in the second tab:

   ```text
   @claude Add a one-line comment above the loop in sum_settlement_entries.
   ```

   Click **Comment** in the first tab, then right away in the second. The first run can push its change in under a minute,
   and the second request has to be posted before that.

6. Open the **Actions** tab straight away. The first run should be **In progress**, with the second run above it
   **Pending**. The concurrency group is making it wait.

7. Stay on the page until both runs end, and reload it if it doesn't refresh on its own. The first run should be green and
   the second one should have failed.

8. Open the failed run and click the `claude` job. Type this in **Search logs** and press Return:

   ```text
   updated after
   ```

   You should see `PR #7 was updated after the trigger`, followed by
   `Mention Claude again to run on the latest version.` The first run pushed a change while the second one waited, so Claude
   Code Action stopped the second run before Claude did any work.

9. Go back to the pull request and scroll to the bottom. The first run's commit is there, and below it a comment from
   Claude asks you to mention Claude again. Only the first request landed, so you can read that change on its own before
   you ask for the second one.

Claude writes its edits and comments fresh each time, so your wording won't match the video exactly.

## Clean up

1. Delete the repository, which also removes its issues, pull request, runs, and secret. The first command gives the
   GitHub CLI permission to delete repositories:

   ```shell
   gh auth refresh --scopes delete_repo
   gh repo delete <your GitHub username>/ledger-api-serial
   ```

   Type the repository name when it asks you to confirm.

2. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, click
   **Configure** next to Claude, and uninstall it.
3. If you made the API key only for this demo, delete it in the Claude Console.
4. Delete your copy of the `ledger-api-serial` folder.
