# Following an issue to a pull request

## What this demo shows

Hand a GitHub issue to Claude Code, follow its run to a pull request, and check the tests and changed files before anyone merges it.

## What you need

- Git 2.31 or later with your name and email configured, GitHub CLI (`gh`) 2.3 or later, and a current version of Google Chrome.
- A personal GitHub account. This demo uses a public repository and standard GitHub-hosted runners, so running GitHub Actions and protecting `main` are free. The Tests workflow runs Python 3.12 on GitHub.
- A [Claude Console account](https://platform.claude.com/) with API credits and an API key. Anthropic charges for the tokens Claude Code uses during each run.

## Set up

1. Copy `files/billing-api-preview` to a place you can edit, including the hidden `.github` folder and `.gitignore` file. In `.github/workflows/claude.yml`, replace `<your GitHub username>` with your own username and keep the quotes. Only your `@claude` comments start the Claude Code job.

2. Open a terminal in your copy of `billing-api-preview`. Initialize `main` and commit the starter files.

   ```shell
   git init --initial-branch main
   ```

   ```shell
   git add --all
   ```

   ```shell
   git commit -m "Add the billing-api service"
   ```

3. Sign in with the same GitHub account in Chrome and the CLI. In the CLI prompt, choose HTTPS, allow GitHub CLI to authenticate Git, and authorize the `workflow` scope so you can push both workflows.

   ```shell
   gh auth login --scopes workflow
   ```

4. Create and push to a new public repository in your personal account.

   ```shell
   gh repo create billing-api-preview --public --source=. --push
   ```

   On GitHub, open **Actions** and wait for the **Tests** run on `main` to pass.

5. On **Issues**, open the repository's first issue. The workflow uses `Closes #1` to link the pull request to it.

   Title

   ```text
   Update pytest to 9.2.0
   ```

   Description

   ```markdown
   ## Goal

   Update pytest, the test runner in `requirements.txt`, from 9.1.1 to 9.2.0.

   ## File to change

   `requirements.txt`

   ## Done when

   `pytest` passes with the new version installed.
   ```

6. In your GitHub account settings, go to **Developer settings > Personal access tokens > Fine-grained tokens**. Create a token with a short expiration for `billing-api-preview` only. Give it **Contents**, **Issues**, and **Pull requests** read and write access.

7. From the same terminal folder, save both Actions secrets. Paste the GitHub token at the first prompt and the Claude API key at the second.

   ```shell
   gh secret set PR_TOKEN
   ```

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

8. Under the repository's **Settings > Branches**, add a branch protection rule for `main`. Require a pull request with one approval, dismiss stale approvals on new commits, require the `test` status check and an up-to-date branch, and select **Do not allow bypassing the above settings**. Save the rule.

## Steps

1. Open `.github/workflows/claude.yml` on `main`. Find **Checkout**, **Run Claude Code**, and **Open pull request**.
2. Open **Issues > Update pytest to 9.2.0**. Check the file to change and the test requirement, then post this comment.

   ```text
   @claude Update pytest from 9.1.1 to 9.2.0 in requirements.txt only. Install requirements, run pytest, and commit the passing change with Closes #1. Do not open a pull request; the workflow opens it.
   ```

   A tracking comment appears under your username and says Claude Code is working.

3. When the tracking comment says Claude finished, click **View job**. Open the **claude** job in the successful run. Expand **Open pull request** and follow the URL in its log.
4. Read the pull request summary. It reports the pytest update and passing tests. Wait for **Tests** to finish and reload. Check that all checks passed and that merging still requires an approving review.
5. Open **Files changed**. The only change should be `pytest==9.1.1` to `pytest==9.2.0` in `requirements.txt`. Leave the pull request open.

## Clean up

1. In the repository's **Settings > Danger Zone**, delete `billing-api-preview`. This also removes the issue, pull request, and Actions secrets.
2. Delete the fine-grained token in your GitHub account settings. Delete the API key in Claude Console if you made it for this demo.
