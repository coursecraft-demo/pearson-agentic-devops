# Separating agent secrets

## What this demo shows

You'll give the Claude Code API key and a sample staging key separate GitHub environments. Then you'll check that Claude Code can still fix an issue while its job can't read the staging key.

## What you need

- Google Chrome on macOS, a text editor, Git 2.31 or later with your commit name and email configured, and GitHub CLI 2.102 or later.
- A GitHub account that can create a public repository and install the Claude GitHub App. The standard GitHub-hosted runner is free in a public repository. [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- A [Claude Console](https://platform.claude.com/) account with API credit and an API key you can revoke after the exercise. Claude bills for tokens used in the two runs. [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions)

## Set up

1. Copy `files/parcel-api` to a working folder, including its hidden `.github` folder. Open Terminal in your copy of `parcel-api`. Sign in to GitHub and accept the prompt to use your GitHub credentials for Git.

   ```sh
   gh auth login --hostname github.com --git-protocol https --web --scopes workflow
   ```

2. Make the first commit on `main` and publish it in a new public repository under your account.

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

   On GitHub, check that `main` shows the new commit and that **Actions** lists **Claude Code**. Give the Claude GitHub App access to this repository. [Claude GitHub App](https://github.com/apps/claude)

3. Set the two repository secrets. Enter your Claude API key at the first prompt and a made-up value such as `sample-staging-value` at the second. Each command should confirm it set the named secret.

   ```sh
   gh secret set ANTHROPIC_API_KEY
   ```

   ```sh
   gh secret set STAGING_DEPLOY_KEY
   ```

4. From **Issues**, open these two issues in order.

   - **Fix the plural in the delay message**

     `shipmentDelayed` in `src/routes/shipments.ts` says "delayed by 3 day". Say "1 day" for one day and "3 days" for more than one.

   - **Fix the typo in the not found message**

     `shipmentNotFound` in `src/routes/shipments.ts` says "Shipmnt". Change it to "Shipment".

   Post `@claude please fix this` on issue #1 and wait for Claude's finished reply. Leave issue #2 open for the second run.

## Steps

1. In **Settings → Secrets and variables → Actions**, confirm both names appear under **Repository secrets**. Find **Check secret boundary** in `.github/workflows/claude.yml`. The step checks whether `STAGING_CHECK` has a value and prints the result. In the run linked from issue #1, open the `claude` job and confirm the step reports `STAGING_DEPLOY_KEY reachable`.
2. In **Settings → Environments**, create `staging`. Under **Required reviewers**, add your GitHub username and save the protection rules. Create `agent` with no required reviewers. [GitHub environment settings](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
3. Set the environment secrets. At each prompt, enter the same value you used in setup. Wait for both success messages.

   ```sh
   gh secret set STAGING_DEPLOY_KEY --env staging
   ```

   ```sh
   gh secret set ANTHROPIC_API_KEY --env agent
   ```

   Now delete the repository copies.

   ```sh
   gh secret delete STAGING_DEPLOY_KEY
   ```

   ```sh
   gh secret delete ANTHROPIC_API_KEY
   ```

   Reload the secrets page. The two secrets should appear under their environments, and **Repository secrets** should be empty.

4. In `.github/workflows/claude.yml`, add `environment: agent` just after `runs-on: ubuntu-latest`, at the same indentation. Save the file. The commit should report one insertion, and the push should update `main`.

   ```sh
   git commit -am "Run the agent job in the agent environment"
   ```

   ```sh
   git push
   ```

5. Post `@claude please fix this` on issue #2. When Claude finishes, open the linked run and its `claude` job. **Check secret boundary** should report `STAGING_DEPLOY_KEY blocked`, and **Run Claude Code** should have a check mark. Claude's reply links to the branch with the spelling fix.

## Clean up

Delete the exercise repository in **Settings → General → Danger Zone**. That removes its environments, secrets, issues, branches, and runs. Revoke the exercise API key in Claude Console. If you installed the Claude GitHub App for this exercise alone, uninstall it in your GitHub account settings.
