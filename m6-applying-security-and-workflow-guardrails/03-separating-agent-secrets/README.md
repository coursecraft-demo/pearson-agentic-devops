# Separating agent secrets

## What this demo shows

You'll put Claude Code's API key and a sample staging key in separate GitHub environments. Then you'll check that Claude can still fix an issue while its job can't read the staging key.

## What you need

- A current version of Google Chrome, the nano editor included with macOS, Git 2.31 or later, and GitHub CLI 2.102 or later. Set your Git commit name and email before you start.
- A GitHub account that can create a public repository and install the Claude GitHub App. GitHub's standard hosted runner is free for a public repository. [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- A Claude Console account with API credit and a key for this exercise. Claude charges for API tokens used in both runs. [Claude Console](https://platform.claude.com/) · [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions)

## Set up

1. Copy `files/parcel-api` to a working folder, including the hidden `.github` folder. Open a zsh terminal in your copy. Sign in to GitHub and accept the prompt to use GitHub CLI for Git credentials.

   ```sh
   gh auth login --hostname github.com --git-protocol https --web --scopes workflow
   ```

2. Make the first commit and publish it in a new public repository under your account.

   ```sh
   git init -b main
   ```

   ```sh
   git add .
   ```

   ```sh
   git commit -m "Add the parcel-api service"
   ```

   ```sh
   gh repo create parcel-api-agent-secrets --public --source=. --remote=origin --push
   ```

   On GitHub, confirm **Actions** lists **Claude Code**. Under **Settings → Actions → General**, leave Actions available and set **Workflow permissions** to **Read repository contents and packages permissions**, with **Allow GitHub Actions to create and approve pull requests** unchecked. Install the Claude GitHub App and give it access to the exercise repository. [Claude GitHub App](https://github.com/apps/claude)

3. Enter your Claude Console API key at the hidden prompt. Keep the same terminal open for the rest of the exercise.

   ```zsh
   read -rs 'ANTHROPIC_API_KEY?Claude API key: '
   ```

   ```sh
   STAGING_DEPLOY_KEY='sample-staging-value'
   ```

   Add both values as repository secrets. GitHub CLI should confirm each secret by name.

   ```sh
   printf '%s' "$ANTHROPIC_API_KEY" | gh secret set ANTHROPIC_API_KEY
   ```

   ```sh
   printf '%s' "$STAGING_DEPLOY_KEY" | gh secret set STAGING_DEPLOY_KEY
   ```

4. Open these two GitHub issues in order.

   - **Fix the plural in the delay message**

     `shipmentDelayed` in `src/routes/shipments.ts` says "delayed by 3 day". Say "1 day" for one day and "3 days" for more than one.

   - **Fix the typo in the not found message**

     `shipmentNotFound` in `src/routes/shipments.ts` says "Shipmnt". Change it to "Shipment".

   Post `@claude please fix this` on issue #1 and wait for Claude's finished reply. Leave issue #2 open for the second run.

## Steps

1. Open **Settings → Secrets and variables → Actions** and confirm both keys appear under **Repository secrets**. In `.github/workflows/claude.yml`, find **Check secret boundary**. The step tests whether `STAGING_CHECK` has a value and reports the result. Open the run linked from issue #1, select the `claude` job, and confirm the check reports `STAGING_DEPLOY_KEY reachable`.
2. In **Settings → Environments**, create `staging`. Under **Required reviewers**, add your GitHub username, leave **Prevent self-review** unchecked, and save the protection rules. Create `agent` with no required reviewers. GitHub should ask for approval before a job can start in `staging`. [GitHub environment settings](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
3. In the terminal, save both environment secrets. GitHub CLI should confirm each secret by name.

   ```sh
   gh secret set STAGING_DEPLOY_KEY --env staging --body "$STAGING_DEPLOY_KEY"
   ```

   ```sh
   gh secret set ANTHROPIC_API_KEY --env agent --body "$ANTHROPIC_API_KEY"
   ```

   Now delete the repository copies. Hold off on posting another request until you've pushed the workflow update.

   ```sh
   gh secret delete STAGING_DEPLOY_KEY && gh secret delete ANTHROPIC_API_KEY
   ```

   GitHub CLI should confirm both deletions. Reload the secrets page. Each key should appear under its environment, and **Repository secrets** should be empty.

4. Open the workflow at the `claude` job's `permissions:` line.

   ```sh
   nano -w -t -x +19 .github/workflows/claude.yml
   ```

   Insert this line between `runs-on: ubuntu-latest` and `permissions:`, then press Control-X to save and close nano.

   ```yaml
       environment: agent
   ```

   Commit the change and push it. Git should report one insertion and an update to `main`.

   ```sh
   git commit -am "Run the agent job in the agent environment" && git push
   ```

5. Post `@claude please fix this` on issue #2. When Claude finishes, open the linked run and its `claude` job. **Check secret boundary** should report `STAGING_DEPLOY_KEY blocked`, and **Run Claude Code** should have a check mark. Go back to the issue and confirm Claude's reply links to the branch with the spelling fix.

## Clean up

Delete the exercise repository in **Settings → General → Danger Zone**. GitHub removes the repository's environments, secrets, issues, branches, and runs. Revoke the API key in Claude Console. If you installed the Claude GitHub App just for this exercise, uninstall it from your GitHub account. Close the terminal you used for the exercise to clear the key variables.
