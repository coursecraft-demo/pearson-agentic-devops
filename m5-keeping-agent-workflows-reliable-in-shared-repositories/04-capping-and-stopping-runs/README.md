# Capping and stopping runs

## What this demo shows

You'll cap what a coding agent can cost each month on GitHub Actions and on Anthropic's API. Then you'll shut the agent off
and check that your regular tests still run.

## What you need

- Git 2.31 or later, with your name and email set
- GitHub CLI (`gh`) 2.3 or later
- A web browser
- A GitHub account. The repository you'll make is private, so its workflow runs use the GitHub Actions usage included in
  your plan. GitHub charges for usage past that if you have a payment method on file. Each agent run takes about four
  minutes.
- A Claude Console account with API credit, where you're an organization admin. Anthropic charges for the tokens the agent
  uses, usually a few cents a run.

You don't need Python. The tests run on GitHub, not on your computer.

The agent starts itself every 15 minutes once it's on GitHub, so set this up when you have time to finish the steps and
clean up in one sitting.

## Set up

You'll make your own copy of `ledger-api`, a small ledger service whose agent keeps trying to fix one broken branch. The
commands work in Bash, Zsh, and PowerShell.

The `files` folder holds one folder for each branch:

- `ledger-api`: `main`, with the regular tests and the agent's workflow.
- `ledger-api-statement-export`: the broken branch the agent works on.
- `ledger-api-readme-balance`, `ledger-api-readme-tests`, and `ledger-api-readme-usage`: small README changes from
  teammates.

### 1. Make the repository

1. Copy the `files` folder to a place you can edit. Open a terminal in the `ledger-api` folder of your copy, and run every
   command in this README there.

2. Sign in to GitHub. Choose `GitHub.com` and `HTTPS`, and answer yes when it offers to authenticate Git. The `workflow`
   scope lets you push workflow files.

   ```shell
   gh auth login --scopes workflow
   ```

3. Commit the files:

   ```shell
   git init -b main
   git add --all
   git commit -m "Add the ledger service and its workflows"
   ```

4. Create an empty private repository, and don't push to it yet:

   ```shell
   gh repo create ledger-api-spend-caps --private --source . --remote origin
   ```

### 2. Give the agent its own API key

A spend limit covers every key in a Claude Console workspace, so the agent's key goes in a workspace of its own.

1. Open <https://platform.claude.com/settings/workspaces>, click **Create workspace**, and create one named `ledger-api`.

2. Open <https://platform.claude.com/keys/api-keys> and click **Create key**. If it asks where your code runs, click
   **Somewhere else**. Name the key `ledger-api-actions`, set its scope to the `ledger-api` workspace, and copy it.

3. Store the key as a repository secret. Paste it when the command asks:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

4. Open <https://github.com/apps/claude> and install the Claude GitHub App on your account. Choose **Only select
   repositories** and pick `ledger-api-spend-caps`. If you already have the app, click **Configure** instead and make sure it
   covers that repository.

### 3. Make the branches

1. Make the broken branch:

   ```shell
   git switch -c statement-export main
   cp ../ledger-api-statement-export/statement.py statement.py
   cp ../ledger-api-statement-export/tests/test_statement.py tests/test_statement.py
   git add --all
   git commit -m "Add the monthly statement export"
   ```

2. Make the three README branches, and go back to `main`:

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

### 4. Start the agent

1. Push `main` first, then the other branches:

   ```shell
   git push -u origin main
   git push origin statement-export readme-balance readme-tests readme-usage
   ```

2. Open your repository on GitHub and click the **Actions** tab. If you see **Enable Actions on this repository**, click it.

3. Open two pull requests. Each one starts the regular tests and the agent:

   ```shell
   gh pr create --base main --head readme-balance --title "Explain balance units in the README" --body "Says balances are whole cents."
   gh pr create --base main --head readme-tests --title "Add test instructions to the README" --body "Shows how to run the unit tests."
   ```

4. Wait about five minutes. On the **Actions** tab, both **CI** runs should pass and both **Claude Agent** runs should fail.
   The agent is only allowed two turns, which isn't enough to finish the fix.

## Steps

1. On the **Actions** tab, click **Claude Agent** in the left sidebar. You should see the two failed runs from your pull
   requests. A run marked **Scheduled** was started by the 15-minute timer. GitHub can take an hour to start the first one,
   so don't wait for it.

2. Click **Add test instructions to the README**. **Status** says **Failure**, and **Total duration** is about four minutes.
   Scroll to the bottom to see what the agent's work cost and `Reached maximum number of turns (2)`.

3. Cap the GitHub bill. Open <https://github.com/settings/billing/budgets> and click **New budget**. Then:

   1. Choose **Product-level budget**, keep **Actions** as the product, and click **Next: Configure budget**.
   2. Under **Budget scope**, choose **Repository** and click **Select repository**.
   3. Search for `ledger-api-spend-caps`, click it, and click the green **Select repository** button.
   4. Check that **Stop usage when budget limit is reached** and **Receive budget threshold alerts** are both on.
   5. Type `20` in **Budget amount** and click **Create budget**.

   The new budget should show `$0.00 / $20.00 spent`. GitHub counts only usage from now on.

4. Cap the API bill. Open <https://platform.claude.com/spending/spend-limits> and scroll to **Workspace limits**. Then:

   1. Open the workspace menu, which starts on **Default**, and click `ledger-api`.
   2. Click **Set limit** beside **Monthly spend limit**, type `2`, and click **Set limit**. The page takes whole dollars, and
      `1` is the lowest limit it allows.
   3. In the same section, click **Add notification**, then **Add threshold**. Type `1` and click **Save**.

   You should see a **Monthly spend limit** of `$2`, and **Email notifications** should say it notifies workspace admins at
   `$1`.

   In the video, the workspace had already spent more than $2, so Anthropic refused the agent's next request. Yours has
   spent only a few cents, so the agent keeps working until the workspace reaches $2. After that, a run's summary ends with
   `You have reached your specified workspace API usage limits` and `Cost: $0.0000`.

5. Start the agent by hand, so there's a run going when you shut the agent off. In your repository, go to **Actions**, then
   **Claude Agent**. Click **Run workflow**, then the green **Run workflow** button in the panel. A run marked **Manually
   run by** appears.

   Do the next two steps within three minutes, before that run finishes.

6. On the same page, click the **...** button beside **Run workflow**. Click **Disable workflow**, then click **Disable
   workflow** again to confirm. The page says `This workflow was disabled manually`, but your run keeps going.

7. Open the run that's still **In progress** and click **Cancel workflow**. Its status changes to **Cancelled** in a few
   seconds. If a **Scheduled** run is going too, cancel it the same way.

8. In your terminal, try to start the agent again:

   ```shell
   gh workflow run claude-agent.yml
   ```

   GitHub refuses with `HTTP 422: Cannot trigger a 'workflow_dispatch' on a disabled workflow`.

9. Open one more pull request, the way a teammate would:

   ```shell
   gh pr create --base main --head readme-usage --title "Add a usage example to the README" --body "Shows how to call balance."
   ```

10. Open that pull request on GitHub, wait about half a minute, and expand the checks near the bottom. You should see **All
    checks have passed**, with only **CI / test** in the list. Your regular tests still run, and the agent doesn't.

## Clean up

1. Delete the repository, which also removes its pull requests, runs, and stored secret. The first command gives the GitHub
   CLI permission to delete repositories:

   ```shell
   gh auth refresh --scopes delete_repo
   gh repo delete <your GitHub username>/ledger-api-spend-caps
   ```

   Type the repository name when it asks you to confirm.

2. Delete the budget. Open <https://github.com/settings/billing/budgets>, click the **...** button on the
   `ledger-api-spend-caps` row, and click **Delete**.

3. Archive the `ledger-api` workspace, which also turns off its API key. Open
   <https://platform.claude.com/settings/workspaces>, open the workspace's **...** menu, and click **Archive workspace**. You
   can't undo this, so skip it if you use the workspace for anything else, and delete the `ledger-api-actions` key instead.

4. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, click
   **Configure** next to Claude, and uninstall it.
