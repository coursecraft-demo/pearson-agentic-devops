# Resolving partial PRs

## What this demo shows

You'll look at two unfinished pull requests from Claude Code, Anthropic's coding agent, and decide what each one needs:
another agent run, a small fix by hand, or closing. Then you'll do all three.

## What you need

- Git 2.31 or later, with your name and email set
- GitHub CLI (`gh`) 2.102 or later
- Cursor 3.24 or later, with its `cursor` command installed. Any other text editor works too.
- A current web browser
- A GitHub account. A free one works. The repository you'll make is private, so its workflow runs use the GitHub Actions
  minutes in your plan, and GitHub charges for any you use past that.
- A Claude Console account with API credit, and an API key you create at <https://platform.claude.com>. Anthropic charges
  for the tokens Claude Code uses each time it runs. In this demo, it runs once.

You don't need Node.js. The tests and the style check run on GitHub, not on your computer.

## Set up

The `files` folder holds three versions of `invoice-api`, a billing team's invoice service:

- `invoice-api`: the `main` branch.
- `invoice-api-claude-issue-1-grace-period`: Claude Code's branch for a payment grace period.
- `invoice-api-claude-issue-3-summary-option`: Claude Code's branch for a shorter invoice summary.

You'll turn them into a repository with two issues and two open pull requests. Go in this order, so your numbers match the
ones in the steps.

### 1. Make the repository

1. Copy the whole `files` folder to a place you can edit, and open a terminal in the `invoice-api` folder of your copy. Run
   every command in this README there.

2. Sign in to GitHub. Choose `GitHub.com` and `HTTPS`, and say yes when it asks to authenticate Git. The `workflow` scope
   lets you push the workflow files:

   ```shell
   gh auth login --scopes workflow
   ```

3. Commit the files:

   ```shell
   git init -b main
   git add .
   git commit -m "Add the invoice-api service"
   ```

4. Create a private repository and push to it:

   ```shell
   gh repo create invoice-api-partial-prs --private --source . --push
   ```

### 2. Connect Claude Code

1. Go to <https://github.com/apps/claude> and install the Claude GitHub App on your account. Choose **Only select
   repositories** and pick `invoice-api-partial-prs`. If the app is already on your account, choose **Configure** and make
   sure it covers `invoice-api-partial-prs`.

2. Store your API key as a repository secret. Run this command, then paste `<your key>` when it asks:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

### 3. Add the grace period issue and its pull request

1. Create issue #1:

   ```shell
   gh issue create --title 'Add a payment grace period' --body 'Add a check in `src/billing/grace.js` that says whether an invoice is past due after a grace period, with unit tests. Teams use grace periods from zero days up. With a zero-day grace period, the invoice is due on the invoice date.'
   ```

2. Commit Claude Code's change on its own branch and push it:

   ```shell
   git switch -c claude/issue-1-grace-period
   cp ../invoice-api-claude-issue-1-grace-period/src/billing/grace.js src/billing/grace.js
   cp ../invoice-api-claude-issue-1-grace-period/tests/unit/grace.test.js tests/unit/grace.test.js
   git add .
   git commit -m "Add payment grace period check"
   git push -u origin claude/issue-1-grace-period
   ```

3. Open pull request #2:

   ```shell
   gh pr create --base main --head claude/issue-1-grace-period --title 'Add payment grace period check' --body 'Adds a grace period check for invoices, with unit tests. Closes #1'
   ```

4. Go back to `main` and delete your local copy of the branch. You'll check it out again from the pull request:

   ```shell
   git switch main
   git branch -D claude/issue-1-grace-period
   ```

### 4. Add the invoice summary issue and its pull request

1. Create issue #3:

   ```shell
   gh issue create --title 'Let invoice summaries leave out the customer name' --body 'Add an option to `invoiceSummary` in `src/billing/summary.js` that leaves out the customer name. Keep the name by default.'
   ```

2. Commit Claude Code's change on its own branch and push it:

   ```shell
   git switch -c claude/issue-3-summary-option
   cp ../invoice-api-claude-issue-3-summary-option/src/billing/summary.js src/billing/summary.js
   cp ../invoice-api-claude-issue-3-summary-option/src/billing/refunds.js src/billing/refunds.js
   cp ../invoice-api-claude-issue-3-summary-option/src/utils/currency.js src/utils/currency.js
   git commit -am "Update invoice summary and refactor billing helpers"
   git push -u origin claude/issue-3-summary-option
   ```

3. Open pull request #4, then go back to `main`:

   ```shell
   gh pr create --base main --head claude/issue-3-summary-option --title 'Update invoice summary and refactor billing helpers' --body 'Adds the summary option and tidies the currency and refund helpers. Closes #3'
   git switch main
   ```

In the video, each issue also has a comment that asked Claude Code to fix it. Leave that comment out. Both branches are
already here, and the comment would start another run that you pay for.

## Steps

### Ask Claude Code for the missing piece

1. On GitHub, open pull request #2, **Add payment grace period check**, and click **Files changed**. In
   `src/billing/grace.js`, line 5 only accepts a grace period of more than zero days, and line 8 throws
   `graceDays must be positive` for anything else. The issue asked for zero days too.

2. Most of that change is right, so ask for the rest. Click **Conversation**, add this comment, and click **Comment**:

   ```text
   @claude Add the zero-day grace period case so a zero-day invoice is due on the invoice date, and add a unit test for it.
   ```

   Wait a minute or two. The top of the page goes from `1 commit` to `2 commits`, on the same branch.

### Fix the last line yourself

1. Scroll down to the checks and wait for them to finish. `Tests / test` passes and `Style / style` fails.

2. Click `Style / style`. The log names one line to fix:

   ```text
   src/billing/grace.js:2:36: Use single quotes instead of double quotes.
   ```

   Claude Code writes its commit fresh on each run, so yours can differ from the video. If it fixed this line too, both
   checks pass, and you can go on to the other pull request.

3. Changing one line is quicker than another agent run. Check out the pull request's branch:

   ```shell
   gh pr checkout 2
   ```

   You should see `Switched to a new branch 'claude/issue-1-grace-period'`.

4. Open the file at that line, or open it in your own editor and go to line 2:

   ```shell
   cursor -g src/billing/grace.js:2:36
   ```

5. Change the double quotes around `Net 7` to single quotes, and save the file. Line 2 should now be:

   ```javascript
   export const DEFAULT_GRACE_LABEL = 'Net 7';
   ```

6. Commit the fix:

   ```shell
   git commit -am "Use single quotes in the grace label"
   ```

   You should see `1 file changed, 1 insertion(+), 1 deletion(-)`.

7. Push it to the pull request's branch:

   ```shell
   git push
   ```

8. Give the checks about half a minute to finish, then look at them:

   ```shell
   gh pr checks 2
   ```

   You should see `All checks were successful`, with `Style/style` and `Tests/test` both passing.

### Throw the other pull request away

1. Read what the second issue asked for:

   ```shell
   gh issue view 3
   ```

   It's open, and it asks for one option in one file, `src/billing/summary.js`.

2. On GitHub, open pull request #4, **Update invoice summary and refactor billing helpers**, and click **Files changed**.
   Three files changed. The issue never asked for the changes in `src/billing/refunds.js` or `src/utils/currency.js`, and
   someone would have to undo both before a merge.

3. Close the pull request and delete its branch:

   ```shell
   gh pr close 4 --delete-branch
   ```

   You should see that pull request #4 is closed and `claude/issue-3-summary-option` is deleted.

4. Check the issue again:

   ```shell
   gh issue view 3
   ```

   It's still open, so the work can start over.

## Clean up

1. Delete the repository, which also removes its issues, pull requests, and secret. The first command gives the GitHub CLI
   permission to delete repositories:

   ```shell
   gh auth refresh --scopes delete_repo
   gh repo delete <your GitHub username>/invoice-api-partial-prs
   ```

   Type the repository name when it asks you to confirm.

2. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, choose
   **Configure** next to Claude, and uninstall it.

3. If you made an API key only for this demo, delete it in the Claude Console so nobody can use it.
