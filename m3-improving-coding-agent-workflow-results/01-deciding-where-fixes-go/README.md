# Deciding where fixes go

## What this demo shows

You'll review a pull request that Claude Code wrote, find two problems with that change, and decide where to fix each one: in the GitHub issue, or in `CLAUDE.md`, the instructions file Claude Code reads on every run.

## What you need

- Git 2.31 or later, with your name and email set
- GitHub CLI (`gh`) 2.3 or later
- Google Chrome 157.0 or later, or another current web browser
- A GitHub account (a free account works). The repository you'll create is private, so each Actions run uses GitHub Actions minutes from your plan, and GitHub charges for minutes you use past your plan limit.
- A Claude Console account with API credit, and an API key created at <https://platform.claude.com>. Anthropic charges for the tokens Claude Code uses when generating the pull request.

You don't need Node.js locally. Claude Code runs the project's tests on GitHub Actions, not on your computer.

## Set up

The demo starts with an open pull request, so you'll create your own `invoice-api` repository and have Claude Code open a pull request.

### 1. Put the project on GitHub

1. Copy the whole `files/invoice-api` folder to a place you can edit. That folder includes a `.github` folder with the workflow that runs Claude Code. Your file manager may hide `.github` because the folder name starts with a dot.

2. Open a terminal in your copy, and run every command in this setup there. Sign in to GitHub first. Choose `GitHub.com` and `HTTPS`, and answer yes when `gh` asks to authenticate Git. The `workflow` scope lets you push the workflow file:

   ```shell
   gh auth login --scopes workflow
   ```

3. Commit the files:

   ```shell
   git init --initial-branch main
   git add --all
   git commit -m "Add the invoice-api service"
   ```

4. Create the private repository and push `main` to GitHub. If you already have an `invoice-api` repository on GitHub, delete or rename that repository first:

   ```shell
   gh repo create invoice-api --private --source . --push
   ```

Keep this repository private. The workflow sets `show_full_output: true`, so the run's log shows everything Claude Code reads and runs, and full output can hold secrets.

### 2. Connect Claude Code

1. Open <https://github.com/apps/claude> and install the Claude GitHub App on your GitHub account. Choose **Only select repositories** and pick `invoice-api`. If you already installed the Claude GitHub App, click **Configure** and make sure the app covers `invoice-api`.

2. Store your API key as a repository secret. Paste the key when `gh` prompts you:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

3. Open the repository's **Actions** tab. If you see **Enable Actions on this repository**, click that button.

### 3. Have Claude Code write the pull request

1. On the repository's **Issues** tab, create an issue with this title:

   ```text
   Add a tax-exemption field to invoices
   ```

   Use this description. The `@claude` mention at the start triggers Claude Code as soon as you create the issue:

   ```markdown
   @claude Some customers are tax-exempt. Add a field to invoices that marks an invoice as tax-exempt, so exempt invoices are not charged tax.
   ```

2. Wait until the top of Claude's comment on the issue says `Claude finished`, which usually takes a minute or two.

3. Click **Create PR ➔** in Claude's comment, then click **Create pull request**. Leave the pull request open without merging.

If Claude Code asks you a question instead of changing the code, open the video's pull request yourself. Start a branch:

```shell
git switch --create tax-exempt-field
```

Copy everything in `files/invoice-api-claude-issue-2-20261203-2112` into your `invoice-api` folder, replacing the files that are there. Then commit the changed files, push the branch, and open the pull request:

```shell
git add src tests
git commit -m "Add taxExempt field to invoices"
git push --set-upstream origin tax-exempt-field
gh pr create --base main --title "Add tax-exemption field to invoices" --body "Adds an optional taxExempt field to Invoice. Adds unit tests for exempt and non-exempt invoices. Closes #1"
```

If you open the pull request this way, skip steps 3 through 5 in **Steps**, because no Claude Code run generated the pull request or ran tests.

## Steps

You look after `invoice-api` for a billing team. The finance team wants to mark some invoices as tax-exempt, and each exempt invoice also needs the certificate number that proves the customer doesn't owe sales tax. Is Claude Code's pull request ready to merge?

Claude Code writes its change and closing report fresh on each run, so your results can differ from the video. The results below are the ones from the video.

1. Open the pull request and read the description. The description says Claude Code added unit tests, without naming which tests ran.

2. Click **Files changed** and find `src/invoices/invoice.ts`. The only new field on `Invoice` is a yes-or-no flag:

   ```typescript
   taxExempt?: boolean;
   ```

   There's nowhere to store the certificate number. That's the first problem.

3. Click **Actions** and open the run named **Add a tax-exemption field to invoices** that has a green check mark. A skipped run with the same name comes from Claude's own comment and didn't start Claude Code.

4. Click the **claude** job, then click **Run Claude Code** to open the job's log. In **Search logs**, enter:

   ```text
   npm test 2>&1
   ```

   That search jumps to the `npm test 2>&1 | tail -15; git diff --stat` command Claude Code ran, skipping matches in the README and comments. If your own run didn't include `2>&1`, search for `npm test` and step through the matches until you reach a line starting with `"command"`.

5. Replace the search text with this string, including the quotes and trailing space:

   ```text
   "result": "
   ```

   The single match is the start of Claude Code's closing report. In the video, that closing report says the unit tests pass (7 of 7), and that Claude Code didn't run the integration tests because the README says not to run them on branches. Integration tests are the slower tests that check the service's parts together, and skipping those tests is the second problem.

6. Open the issue again and read the description. The issue asks for a tax-exempt field and for no tax on exempt invoices, with no mention of a certificate number, so Claude Code couldn't have known about the requirement.

7. Click **Code** and look at the file list. There's no `CLAUDE.md`. Then read **Tests** in the README below the file list. The README tells contributors to leave the integration tests to the nightly build on `main`. That works for a teammate, who can fix a failure the next morning. Claude Code's run is already over by then, so those integration tests need to pass before anyone reviews Claude Code's pull request.

8. Go back to the pull request and post this comment, which sends each fix to the right place:

   ```markdown
   In the GitHub issue, ask for the exemption certificate number, because only this change needs one.

   In a new `CLAUDE.md`, tell Claude Code to run the integration tests and list which tests ran, because every change needs both. Add a line saying the README testing note is for people.
   ```

   You should see your comment on the pull request, with one paragraph for each place. Because the comment doesn't mention `@claude`, Claude Code doesn't start again. You'll only see another skipped run under **Actions**.

To decide where the next fix goes, ask whether only one change needs the fix or every change does. If only one change needs the fix, update the issue. If every change needs the fix, update `CLAUDE.md`.

## Clean up

1. Delete the repository. On GitHub, open `invoice-api`, go to **Settings**, scroll to **Danger Zone**, and click **Delete this repository**. Deleting the repository removes the issue, the pull request, the Actions runs, and the stored secret too.
2. If you created the API key only for this demo, delete the key in the Claude Console. Deleting the repository doesn't cancel the API key.
3. If you don't use the Claude GitHub App anywhere else, open <https://github.com/settings/installations>, click **Configure** next to Claude, and uninstall the app.
