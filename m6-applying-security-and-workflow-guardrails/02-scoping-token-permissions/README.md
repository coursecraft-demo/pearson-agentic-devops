# Scoping token permissions

## What this demo shows

Narrow the `GITHUB_TOKEN` permissions that Claude Code receives in GitHub Actions, verify in the run logs that Claude Code used the job's own token with only the allowed grants, and confirm Claude Code still pushes a fix.

## What you need

- Git 2.31 or later, a text editor, and the latest Google Chrome or another [browser GitHub supports](https://docs.github.com/en/get-started/using-github/supported-browsers).
- A personal GitHub account with [SSH set up for Git pushes](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/about-ssh). Standard GitHub-hosted runners are free in a public repository. [GitHub Actions billing](https://docs.github.com/en/actions/concepts/billing-and-usage)
- A Claude Console account with API credits and a [Developer API key](https://platform.claude.com/docs/en/get-api-key). Claude Code calls the Claude API on both runs, and Anthropic bills for model token usage. [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing)

## Set up

1. Copy `files/parcel-api-permissions` to a writable location on your computer. Keep `README.md`, `package.json`, `src/routes/shipments.ts`, and `.github/workflows/claude.yml` in place, including the hidden `.github` folder.
2. Find your numeric GitHub user ID by opening `https://api.github.com/users/<your GitHub username>` in a browser (replacing `<your GitHub username>` with your account name) and copying the number next to `"id"`. [GitHub REST API: Users](https://docs.github.com/en/rest/users/users) In your copied `.github/workflows/claude.yml`, replace `<your GitHub account ID>` with your numeric user ID, leaving the square brackets and single quotes intact. The workflow uses the numeric ID allowlist so only comments from your account trigger Claude Code, and the existing `github_token` input makes Claude Code use the job's own token.
3. In your personal GitHub account, create an empty public repository named `parcel-api-permissions`, with Issues enabled. Under **Settings > Actions > General > Workflow permissions**, select **Read and write permissions** and click **Save**. Under **Settings > Secrets and variables > Actions**, create a repository secret named `ANTHROPIC_API_KEY` with your Claude API key. Enter the key only in the secret's value field.
4. Open a terminal in the copied `parcel-api-permissions` folder. If you haven't set a Git author name and email, follow [GitHub's Git setup guide](https://docs.github.com/en/get-started/git-basics/set-up-git). Run these commands one at a time, replacing `<your GitHub username>` with your account name.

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

   Refresh the repository's **Code** page. All four starter files should appear on `main`. Check that **Actions** lists **Claude Code** before posting any comments.

5. Open these two issues in order, using each heading as the title and the quoted text as the body.

   **Change status wording to in transit**

   > In `src/routes/shipments.ts`, `shipmentStatus` should say a shipment is "in transit" instead of "on its way".

   **Trim whitespace from shipment IDs**

   > In `src/routes/shipments.ts`, update `shipmentStatus` to trim leading and trailing whitespace from `id` before formatting the message.

6. As the repository owner, post this comment on the first issue and wait for the run under **Actions** to show **Success**. Leave the second issue open with no comments.

   ```text
   @claude please fix this
   ```

## Steps

1. In **Actions**, open the run for issue #1 (`Change status wording to in transit`), click the **claude** job, and expand **Set up job > GITHUB_TOKEN Permissions**. Check that `Contents: write` and `Issues: write` appear alongside unrelated write grants such as `Deployments: write`, `Packages: write`, and `SecurityEvents: write`.
2. Under **Settings > Actions > General > Workflow permissions**, **Read and write permissions** is selected. Choose **Read repository contents and packages permissions**, then click **Save**. The page returns to the top with the confirmation banner `Default workflow permissions settings saved.`
3. Open `.github/workflows/claude.yml` in your text editor and insert these three lines between `runs-on: ubuntu-latest` and `steps:`. Keep the existing `github_token` input line, and don't add `id-token` or extra permissions.

   ```yaml
       permissions:
         contents: write
         issues: write
   ```

   Save the workflow file. From your `parcel-api-permissions` folder, commit and push the change to `main`:

   ```bash
   git commit -am "Limit the Claude job token" && git push
   ```

   Git should report `1 file changed, 3 insertions(+)` and the push should end with `main -> main`.

4. Open issue #2 (`Trim whitespace from shipment IDs`) and post this comment as the repository owner.

   ```text
   @claude please fix this
   ```

   The comment posts on issue #2 and the comment box clears.

5. Open **Actions** and wait for the new `Trim whitespace from shipment IDs` run to appear at the top and show **Success** (the Actions list refreshes automatically about every 30 seconds). Click the run, click **claude** under **All jobs**, expand **Set up job**, scroll down if needed, and expand **GITHUB_TOKEN Permissions**. You should see only three grants: `Contents: write`, `Issues: write`, and `Metadata: read`.
6. Collapse **Set up job**, then expand **Run Claude Code**. Click **Search logs**, enter this line, and press Enter (Return on macOS):

   ```text
   Using provided GITHUB_TOKEN for authentication
   ```

   The **Run Claude Code** log should highlight `Using provided GITHUB_TOKEN for authentication`, confirming Claude Code used the job's own token instead of requesting a separate Claude GitHub App token. [GitHub's guide to searching run logs](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs)

7. Return to issue #2. Under your comment, the `github-actions` reply states that Claude finished the task and links to a `claude/issue-2-` branch and **Create PR**. Click the `claude/issue-2-` branch link, note the branch name in the address bar, and open `https://github.com/<your GitHub username>/parcel-api-permissions/compare/main...<branch name>` (replacing `<branch name>` with the branch name from the reply). Scroll down to the diff for `src/routes/shipments.ts`. [GitHub's branch comparison guide](https://docs.github.com/en/pull-requests/how-tos/commit-changes/comparing-commits)

   The added line should trim spaces from `id` before formatting the shipment message:

   ```ts
   return `Shipment ${id.trim()} is on its way.`;
   ```

## Clean up

Delete your practice repository from **Settings > General > Danger Zone**. Deleting the repository removes the issues, workflow runs, branches, and `ANTHROPIC_API_KEY` repository secret. If you created a Claude API key for this demo, revoke the API key on the Claude Console's API keys page.
