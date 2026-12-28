# Capping and stopping runs

## What this demo shows

You'll configure a monthly GitHub Actions budget with threshold alerts for a repository and set a Claude workspace spend limit with an email alert. Then you'll disable the agent workflow, cancel an active run, and confirm your team's regular tests still run.

## What you need

- Git 2.31 or later, with your name and email set in Git config
- GitHub CLI (`gh`) 2.0 or later
- A web browser (the demo uses Google Chrome)
- A GitHub account. The repository is private, so workflow runs use the GitHub Actions usage included in your plan. GitHub charges for paid usage past that included allowance when you have a payment method on file. Each agent run takes about four minutes.
- A Claude Console account with API credit, where you're an organization admin. Anthropic charges for the tokens the agent uses, usually a few cents per run.

You don't need Python on your computer. The tests run on GitHub Actions, not locally.

Once the workflow is on GitHub, the schedule starts a new agent run every 15 minutes. Plan to run the setup, follow the steps, and clean up in one sitting.

## Set up

You'll build your own private copy of `ledger-api`, a small ledger service whose coding agent keeps retrying a broken branch. The commands work in Bash, Zsh, and PowerShell.

The `files` folder holds one folder for each branch:

- `files/ledger-api`: `main`, with the regular tests and the agent's workflow.
- `files/ledger-api-statement-export`: the broken branch the agent tries to fix.
- `files/ledger-api-readme-balance`, `files/ledger-api-readme-tests`, and `files/ledger-api-readme-usage`: small README updates from teammates.

### 1. Create the repository

1. Copy the `files` folder to a place you can edit. Open a terminal in your copy's `files/ledger-api` folder, and run every command in this README from that folder.

2. Sign in to GitHub. Choose `GitHub.com` and `HTTPS`, and answer yes when `gh` offers to authenticate Git. The `workflow` scope lets you push workflow files.

   ```shell
   gh auth login --scopes workflow
   ```

3. Initialize Git on `main` and commit the files:

   ```shell
   git init -b main
   git add --all
   git commit -m "Add the ledger service and its workflows"
   ```

4. Create an empty private repository without pushing yet:

   ```shell
   gh repo create ledger-api-spend-caps --private --source . --remote origin
   ```

### 2. Give the agent a workspace API key

A workspace spend limit covers every API key in that Claude Console workspace, so put the agent's key in a workspace of its own.

1. Open <https://platform.claude.com/settings/workspaces>, click **Create workspace**, and name the workspace `ledger-api`.

2. Open <https://platform.claude.com/keys/api-keys> and click **Create key**. If the page asks where your code runs, click **Somewhere else**. Name the key `ledger-api-actions`, scope the key to the `ledger-api` workspace, and copy the key.

3. Save the key as a repository secret. Paste the key when `gh` prompts you:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

4. Open <https://github.com/apps/claude> and install the Claude GitHub App on your account. Choose **Only select repositories** and pick `ledger-api-spend-caps`. If the app is already installed, click **Configure** instead and include `ledger-api-spend-caps`.

### 3. Create the branches

1. Create the broken `statement-export` branch:

   ```shell
   git switch -c statement-export main
   cp ../ledger-api-statement-export/statement.py statement.py
   cp ../ledger-api-statement-export/tests/test_statement.py tests/test_statement.py
   git add --all
   git commit -m "Add the monthly statement export"
   ```

2. Create the three README branches, then return to `main`:

   ```shell
   git switch -c readme-balance main
   cp ../ledger-api-readme-balance/README.md README.md
   git commit -am "Explain balance units in the README"
   git switch -c readme-tests main
   cp ../ledger-api-readme-tests/README.md README.md
   git commit -am "Add test instructions to the README"
   git switch -c readme-usage main
   cp ../ledger-api-readme-usage/README.md README.md
   git commit -am "Add a usage example to the README"
   git switch main
   ```

### 4. Push and trigger the opening runs

1. Push `main` first, then push the remaining branches:

   ```shell
   git push -u origin main
   git push origin statement-export readme-balance readme-tests readme-usage
   ```

2. Open your repository on GitHub and click the **Actions** tab. If GitHub shows **Enable Actions on this repository**, click that button.

3. Open two pull requests. Each pull request starts both the regular tests and the agent workflow:

   ```shell
   gh pr create --base main --head readme-balance --title "Explain balance units in the README" --body "Says balances are whole cents."
   gh pr create --base main --head readme-tests --title "Add test instructions to the README" --body "Shows how to run the unit tests."
   ```

4. Wait about five minutes. On the **Actions** tab, both **CI** runs should pass and both **Claude Agent** runs should fail. The agent only gets two turns, which isn't enough to fix `statement-export`.

## Steps

1. On the **Actions** tab, click **Claude Agent** in the left sidebar. You should see the `claude-agent.yml` link under the **Claude Agent** name, `Auto-refresh: 30s`, and the failed runs from your pull requests. GitHub can take up to an hour to start the first **Scheduled** run, so don't wait for one.

2. Click the `claude-agent.yml` link under **Claude Agent**. At the top of the file, under `on`, you should see three triggers: `schedule`, `pull_request`, and `workflow_dispatch`. Scroll down to see the whole job: checking out `statement-export`, running the test suite, and calling `anthropics/claude-code-action@v1` with `secrets.ANTHROPIC_API_KEY` and `claude_args: "--max-turns 2"`.

3. Click your browser's back arrow to return to the **Claude Agent** runs list, and scroll down to see the pull request runs.

4. Click **Add test instructions to the README**. The summary shows **Triggered via pull request**, **Status** `Failure`, and a **Total duration** of about four minutes. Scroll to the bottom to see the token usage, a **Cost** of a few cents, a **Duration** of a few seconds, and `Execution failed: Reached maximum number of turns (2)`.

5. Cap the GitHub bill. Open <https://github.com/settings/billing/budgets> and click **New budget**. Then:

   1. Scroll to **Budget type**, choose **Product-level budget** (with **Actions** selected), and click **Next: Configure budget**.
   2. Under **Budget scope**, click **Repository**, then click **Select repository**.
   3. Search for `ledger-api-spend-caps`, select `<your GitHub username>/ledger-api-spend-caps`, and click the green **Select repository** button. The form reads `1 selected`.
   4. Scroll down until **Create budget** is in view. Confirm the form notes that usage before budget creation isn't counted in the current billing cycle, and that **Stop usage when budget limit is reached** and **Receive budget threshold alerts** (at 75%, 90%, and 100%) are both checked.
   5. Enter `20` in **Budget amount** and click **Create budget**.

   The new row should show `<your GitHub username>/ledger-api-spend-caps`, **Actions**, and `$0.00 / $20.00 spent`.

6. Cap the API bill. Open <https://platform.claude.com/spending/spend-limits> and scroll to **Workspace limits**. Then:

   1. Switch the workspace menu from **Default** to `ledger-api`.
   2. Click **Set limit** beside **Monthly spend limit**, enter `2`, and click **Set limit** in the dialog. The page shows `Spend limit saved` and a **Monthly spend limit** of `$2`.
   3. Wait a few seconds for the `Spend limit saved` banner to clear. Under **Workspace limits** (not the organization section above), click **Add notification**, then click **Add threshold**. Type `1` to replace the selected `100`, and click **Save**.
   4. Scroll to the bottom to see both settings together. **Email notifications** should read `Notify workspace admins when monthly spend reaches $1.`

   In the demo, the `ledger-api` workspace had already spent more than `$2` that month, so the page showed `100% used` and paused API requests right away. Your new workspace has spent only a few cents, so the agent keeps running until monthly spend reaches `$2`.

7. Test the workspace cap with a manual run. Go back to the **Claude Agent** workflow page on GitHub and scroll to the top. Click **Run workflow**, keep the branch on `main`, and click the green **Run workflow** button in the panel. A queued `Claude Agent` row marked **Manually run by** appears. Wait about four minutes without reloading until the run fails (a **Scheduled** run may appear above the manual run while you wait). Open the failed **Manually run by** row and scroll to the bottom. Once your workspace has reached `$2`, the summary shows `You have reached your specified workspace API usage limits`, the date access returns (the first of the next month, UTC), and `Cost: $0.0000`. If your workspace is still under `$2`, the run fails at the turn limit with a small API charge instead.

8. In your terminal, start another manual run so one is going when you turn off the workflow:

   ```shell
   gh workflow run claude-agent.yml
   ```

   Finish the next two steps within three minutes, before the 210-second test in `statement-export` ends and the run finishes.

9. Return to the **Claude Agent** workflow page on GitHub and verify the new **Manually run by** row is queued or **In progress**. Click the **...** button beside **Run workflow**, click **Disable workflow**, and click **Disable workflow** in the confirmation dialog (`Disabling this workflow prevents future runs until it is enabled again.`). The page shows `This workflow was disabled manually.` and a **Disabled** badge, while the **Manually run by** run stays **In progress**.

10. Click **Claude Agent** in the **Manually run by** row that's still **In progress**, then click **Cancel workflow**. Without reloading, **Status** changes to **Cancelled** within about 15 seconds. If a **Scheduled** run is also going, cancel that run the same way.

11. In your terminal, try to start the agent workflow again:

    ```shell
    gh workflow run claude-agent.yml
    ```

    GitHub refuses with `HTTP 422: Cannot trigger a 'workflow_dispatch' on a disabled workflow`.

12. Open one more pull request from `readme-usage`, the way a teammate would:

    ```shell
    gh pr create --base main --head readme-usage --title "Add a usage example to the README" --body "Shows how to call balance."
    ```

    Wait about 30 seconds for `CI` to finish.

13. On GitHub, click **Pull requests** in the repository navigation bar. **Add a usage example to the README** appears at the top with a green `1/1`, above the two older pull requests with a red `1/2`. Open **Add a usage example to the README**, scroll down to **All checks have passed** (`1 successful check`), and click the arrow on the right to expand the list. Only `CI / test (pull_request)` appears, with no **Claude Agent** check.

## Clean up

1. Delete the repository, which also removes its pull requests, workflow runs, and stored secret. First add repository deletion permission to GitHub CLI:

   ```shell
   gh auth refresh --scopes delete_repo
   ```

   Then delete the repository, typing `<your GitHub username>/ledger-api-spend-caps` when `gh` asks you to confirm:

   ```shell
   gh repo delete <your GitHub username>/ledger-api-spend-caps
   ```

2. Delete the GitHub Actions budget. Open <https://github.com/settings/billing/budgets>, click the **...** menu on the `<your GitHub username>/ledger-api-spend-caps` row, and click **Delete**. GitHub's budget count header can keep counting the deleted budget for several minutes.

3. Remove the Claude Console resources. Open <https://platform.claude.com/settings/workspaces>, open the `ledger-api` workspace's **...** menu, and click **Archive workspace**, which also turns off the `ledger-api-actions` key. You can't undo archiving, so if you want to keep the `ledger-api` workspace, instead remove the `$2` monthly spend limit and `$1` email notification on <https://platform.claude.com/spending/spend-limits> and delete the `ledger-api-actions` key on <https://platform.claude.com/keys/api-keys>.

4. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, click **Configure** next to Claude, and uninstall the app.
