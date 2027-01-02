# Running one coding-agent job at a time per pull request

## What this demo shows

You'll see two Claude Code jobs race to push to the same branch, then use a GitHub Actions concurrency group to run one job at a time on each pull request.

## What you need

- Git 2.31 or later with your name and email set, GitHub CLI 2.3 or later, and a current web browser.
- A GitHub account. The private repo uses GitHub-hosted runner minutes from your plan. GitHub bills for runner time past your included minutes. [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- A Claude Console account with API credit and a developer API key. API usage is billed by tokens. [Create an API key](https://platform.claude.com/docs/en/get-api-key) · [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing)

## Set up

1. Copy `files/ledger-api-serial`, including the hidden `.github` folder, to a place you can edit. Open a terminal in the copy. Sign in to GitHub.com over HTTPS and agree to authenticate Git.

   ```sh
   gh auth login --scopes workflow
   ```

2. Create the `main` branch, commit the starter files, and push them to a new private repo on your personal account. Check that `main` shows `.github/workflows/claude.yml` on GitHub.

   ```sh
   git init -b main
   ```

   ```sh
   git add --all
   ```

   ```sh
   git commit -m "Initial ledger-api service and Claude workflow"
   ```

   ```sh
   gh repo create ledger-api-serial --private --source=. --remote=origin --push
   ```

3. In this demo repo, open **Settings > Actions > General**. Under **Actions permissions**, allow all actions and reusable workflows. Under **Workflow permissions**, choose **Read and write permissions**, select **Allow GitHub Actions to create and approve pull requests**, and save. [GitHub Actions repository settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)

4. Install or configure the [Claude GitHub App](https://github.com/apps/claude) for `ledger-api-serial`. Set the Actions secret below and paste your own API key when prompted.

   ```sh
   gh secret set ANTHROPIC_API_KEY
   ```

5. In **Issues**, create the six issues below in order so the pull request gets number 7. Use `Historical team issue.` as the full description of each issue, and close each one.

   | Issue | Title |
   | --- | --- |
   | #1 | Add Decimal parsing helper for settlement batches |
   | #2 | Document ledger-api local test command |
   | #3 | Reject missing amount keys in settlement entries |
   | #4 | Add currency symbol formatting helper |
   | #5 | Cover empty settlement entry lists in tests |
   | #6 | Round settlement totals to cents |

6. Create the pull request branch.

   ```sh
   git switch -c claude/issue-6
   ```

   From `files/ledger-api-serial-claude-issue-6`, copy `src/` and `tests/` into your working copy, replacing the existing files. Commit and push, then open the pull request. Its URL should end in `/pull/7`.

   ```sh
   git add --all
   ```

   ```sh
   git commit -m "Round settlement totals to cents"
   ```

   ```sh
   git push -u origin claude/issue-6
   ```

   ```sh
   gh pr create --base main --head claude/issue-6 --title "Round settlement totals to cents" --body "Rounds settlement totals to two decimal places using ROUND_HALF_UP. Addresses #6."
   ```

7. Open the pull request in two tabs. Paste one request in each tab, then post them seconds apart. Wait for the two jobs you started to finish in **Actions**.

   ```text
   @claude Add a docstring note on format_settlement_total explaining that negative zero renders as $0.00.
   ```

   ```text
   @claude Add a short inline comment above the rounded.is_zero() check in format_settlement_total explaining why abs() is used.
   ```

## Steps

1. In **Actions**, open the later run you triggered and expand **claude > Run Claude Code**. In **Search logs**, look for `rejected`. A collision shows `HEAD -> claude/issue-6 (fetch first)`. Search for `Successfully rebased` and look for the later `HEAD -> claude/issue-6` push. Both runs can finish green after a retry. If neither log shows a rejected push, the pushes missed each other. Continue with the workflow edit.

2. Open `.github/workflows/claude.yml` on `main` and edit the `claude` job. Insert this block between `runs-on: ubuntu-latest` and `steps:`, with `concurrency:` aligned with both keys. Commit to `main`, where GitHub reads the comment-triggered workflow.

   ```yaml
       concurrency:
         group: claude-agent-${{ github.event.issue.number }}
         cancel-in-progress: false
   ```

   Each pull request gets its own group. An active job can finish while the second one waits. [GitHub Actions concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)

3. Reload the pull request and post these two requests seconds apart. Open **Actions** right away. Look for one run **In progress** and the other **Pending**.

   ```text
   @claude Add a docstring note on sum_settlement_entries saying it returns a Decimal.
   ```

   ```text
   @claude Add a one-line comment above the loop in sum_settlement_entries.
   ```

4. Once the runs finish, open the failed run's `claude` job and search the log for `updated after`. Look for `PR #7 was updated after the trigger` and `Mention Claude again to run on the latest version.` The first job pushed while the second waited. On the pull request, check for one new commit and a comment from Claude asking you to mention it again.

## Clean up

1. In the demo repo, open **Settings > General > Danger Zone** and delete `ledger-api-serial`. This removes its issues, pull request, workflow runs, and secret.
2. If you installed the app just for this demo, uninstall it from [GitHub App installations](https://github.com/settings/installations).
3. Revoke the demo API key in the Claude Console if you created one for this demo, and delete your local working copy.
