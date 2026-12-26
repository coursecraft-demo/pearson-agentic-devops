# Scoping token permissions

## What this demo shows

Limit the `GITHUB_TOKEN` that Claude Code uses in GitHub Actions, then check the job log to see that Claude can still push a fix with fewer permissions.

## What you need

- Git 2.31 or later, a text editor, and the latest Google Chrome or another [browser GitHub supports](https://docs.github.com/en/get-started/using-github/supported-browsers).
- A personal GitHub account with [SSH set up for Git pushes](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/about-ssh). The standard GitHub-hosted runner is free in this public repository. [GitHub Actions billing](https://docs.github.com/en/actions/concepts/billing-and-usage)
- A Claude Console account with API credits and a [Developer API key](https://platform.claude.com/docs/en/get-api-key). Claude Code calls the Claude API on both runs, and Anthropic bills for model token usage. [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing)

## Set up

1. Copy `files/parcel-api-permissions` to a writable location. Keep `README.md`, `package.json`, `src/routes/shipments.ts`, and `.github/workflows/claude.yml` in place, including the hidden `.github` folder.
2. In your personal GitHub account, create an empty public repository named `parcel-api-permissions`, with Issues enabled. Under **Settings > Actions > General > Workflow permissions**, select **Read and write permissions** and save. Under **Settings > Secrets and variables > Actions**, create the repository secret `ANTHROPIC_API_KEY` with your own Claude API key. Enter the key only in the secret's value field.
3. Open a terminal in the copied folder. If you haven't set a Git author name and email, follow [GitHub's Git setup guide](https://docs.github.com/en/get-started/git-basics/set-up-git). Run these commands one at a time, replacing `<your GitHub username>` with your account name.

   ```bash
   git init --initial-branch=main
   ```

   ```bash
   git add README.md package.json src/routes/shipments.ts .github/workflows/claude.yml
   ```

   ```bash
   git commit -m "Add parcel-api starter files"
   ```

   ```bash
   git remote add origin 'git@github.com:<your GitHub username>/parcel-api-permissions.git'
   ```

   ```bash
   git push -u origin main
   ```

   Refresh the repository's **Code** page. The starter files should be on `main`. Check that **Actions** lists **Claude Code** before posting any comments.

4. Open these two issues in order, using the headings as titles and the quoted text as the issue bodies.

   **Change status wording to in transit**

   > In `src/routes/shipments.ts`, `shipmentStatus` should say a shipment is "in transit" instead of "on its way".

   **Trim whitespace from shipment IDs**

   > In `src/routes/shipments.ts`, update `shipmentStatus` to trim leading and trailing whitespace from `id` before formatting the message.

5. As the repository owner, post this on the first issue and wait for its run to show **Success** under **Actions**. Leave the second issue open with no comments.

   ```text
   @claude please fix this
   ```

## Steps

1. In **Actions**, open the first issue's run. In **claude > Set up job > GITHUB_TOKEN Permissions**, check that `Deployments: write`, `Packages: write`, and `SecurityEvents: write` appear alongside `Contents: write` and `Issues: write`.
2. Under **Settings > Actions > General > Workflow permissions**, choose **Read repository contents and packages permissions**. Click **Save** and check for the settings confirmation.
3. In `.github/workflows/claude.yml`, insert these five lines between `runs-on: ubuntu-latest` and `steps:`. Keep the existing `github_token` input so Claude Code uses the job's token.

   ```yaml
       permissions:
         contents: write
         pull-requests: write
         issues: write
         actions: read
   ```

   Save the file, then commit and push from your project folder.

   ```bash
   git commit -am "Limit the Claude job token"
   ```

   ```bash
   git push
   ```

   The commit should report five insertions and the push should update `main`.

4. On the second issue, post this comment as the repository owner.

   ```text
   @claude please fix this
   ```

5. Wait for the new run to show **Success**. Open **claude > Set up job > GITHUB_TOKEN Permissions** and look for `Actions: read`, `Contents: write`, `Issues: write`, `Metadata: read`, and `PullRequests: write`. On the second issue, look for a reply with a `claude/issue-2-` branch and a link to open a pull request.

## Clean up

Delete your practice repository from **Settings > General > Danger Zone**. That removes its issues, runs, branches, and repository secret. If you created a Claude API key for this demo, revoke it from the Claude Console's API keys page.
