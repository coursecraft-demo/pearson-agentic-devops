# Deciding where fixes go

## What this demo shows

You'll review a pull request that Claude Code wrote, find two things it got wrong, and decide where to fix each one: in the
GitHub issue, or in `CLAUDE.md`, the instructions file Claude Code reads on every run.

## What you need

- Git 2.31 or later, with your name and email set
- GitHub CLI (`gh`) 2.3 or later
- A current web browser
- A GitHub account. A free one works. The repository you'll make is private, so each run uses GitHub Actions minutes from
  your plan, and GitHub charges for any you use past that.
- A Claude Console account with API credit, and an API key you create at <https://platform.claude.com>. Anthropic charges
  for the tokens Claude Code uses in its one run.

You don't need Node.js. Claude Code runs the project's tests on GitHub, not on your computer.

## Set up

The demo starts with a finished pull request, so you'll make your own `invoice-api` repository and have Claude Code write
one.

### 1. Put the project on GitHub

1. Copy the whole `files/invoice-api` folder to a place you can edit. It includes a `.github` folder with the workflow that
   runs Claude Code. Your computer may hide that folder because its name starts with a dot.

2. Open a terminal in your copy, and run every command in this setup there. Sign in to GitHub first. Choose `GitHub.com` and
   `HTTPS`, and say yes when it asks to authenticate Git. The `workflow` scope lets you push the workflow file:

   ```shell
   gh auth login --scopes workflow
   ```

3. Commit the files:

   ```shell
   git init --initial-branch main
   git add --all
   git commit -m "Add the invoice-api service"
   ```

4. Create the private repository and push to it. If you already have an `invoice-api` repository on GitHub, delete or rename
   that one first:

   ```shell
   gh repo create invoice-api --private --source . --push
   ```

Keep this repository private. The workflow sets `show_full_output: true`, so the run's log shows everything Claude Code
reads and runs.

### 2. Connect Claude Code

1. Open <https://github.com/apps/claude> and install the Claude GitHub App on your account. Choose **Only select
   repositories** and pick `invoice-api`. If you already have the app, click **Configure** and make sure it covers
   `invoice-api`.

2. Store your API key as a repository secret. Paste the key when the command asks for it:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

3. Open the repository's **Actions** tab. If you see **Enable Actions on this repository**, click it.

### 3. Have Claude Code write the pull request

1. On the repository's **Issues** tab, create an issue with this title:

   ```text
   Add a tax-exemption field to invoices
   ```

   And this description. The `@claude` at the start makes Claude Code begin as soon as you create the issue:

   ```markdown
   @claude Some customers are tax-exempt. Add a field to invoices that marks an invoice as tax-exempt, so exempt invoices are not charged tax.
   ```

2. Wait until the top of Claude's comment on the issue says `Claude finished`, which usually takes a minute or two.

3. Click **Create PR ➔** in that comment, then click **Create pull request**. Leave it open, and don't merge it.

If Claude Code asks you a question instead of changing the code, open the video's pull request yourself. Start a branch:

```shell
git switch --create tax-exempt-field
```

Copy everything in `files/invoice-api-claude-issue-2-20261203-2112` into your `invoice-api` folder, replacing the files that
are there. Then push the branch and open the pull request:

```shell
git add src tests
git commit -m "Add taxExempt field to invoices"
git push --set-upstream origin tax-exempt-field
gh pr create --base main --title "Add tax-exemption field to invoices" --body "Adds an optional taxExempt field to Invoice. Adds unit tests for exempt and non-exempt invoices. Closes #1"
```

## Steps

You look after `invoice-api` for a billing team. The finance team wants to mark some invoices as tax-exempt, and each of
those invoices also needs the certificate number that proves the customer doesn't owe sales tax. Is Claude Code's pull
request ready to merge?

Claude Code writes its change and its report fresh on each run, so yours can differ from the video. The results below are the
ones from the video.

1. Open the pull request and read its description. It says Claude Code added unit tests. It doesn't say which tests ran.

2. Click **Files changed** and find `src/invoices/invoice.ts`. The only new field on `Invoice` is a yes or no:

   ```typescript
   taxExempt?: boolean;
   ```

   There's nowhere to put the certificate number. That's the first mistake.

3. Click **Actions** and open the run named **Add a tax-exemption field to invoices** that has a green check mark. A skipped
   run with the same name comes from Claude's own comment, and it didn't start Claude Code.

4. Click the **claude** job, then click **Run Claude Code** to open its log. In **Search logs**, enter:

   ```text
   npm test
   ```

   Go through the matches until you reach one on a line that starts with `"command"`. That's Claude Code running the quick
   unit tests.

5. Replace the search with this, including the quotes and the space:

   ```text
   "result": "
   ```

   The one match is the start of Claude Code's closing report. In the video it says the unit tests pass, and that Claude Code
   didn't run the integration tests because the README says not to run them on branches. Those are the slower tests that
   check the service's parts together, and skipping them is the second mistake.

6. Open the issue again and read its description. It asks for a tax-exempt field and for no tax on those invoices. It never
   asks for a certificate number, so Claude Code couldn't have known about it.

7. Click **Code** and look at the file list. There's no `CLAUDE.md`. Then read **Tests** in the README below the list. It
   tells contributors to leave the integration tests to the nightly build. That works for a teammate, who can fix a failure
   the next morning. Claude Code's run is over by then, so those tests need to pass before anyone reviews its pull request.

8. Go back to the pull request and add this comment, which gives each mistake its fix:

   ```markdown
   In the GitHub issue, ask for the exemption certificate number, because only this change needs one.

   In a new `CLAUDE.md`, tell Claude Code to run the integration tests and list which tests ran, because every change needs both. Add a line saying the README testing note is for people.
   ```

   You should see your comment on the pull request, with one paragraph for each place. It doesn't mention `@claude`, so
   Claude Code doesn't start again. You'll only see another skipped run under **Actions**.

To place the next mistake you find, ask whether only this change needs the fix or every change does. If it's only this one,
fix the issue. If it's every change, fix `CLAUDE.md`.

## Clean up

1. Delete the repository. On GitHub, open `invoice-api`, go to **Settings**, scroll to **Danger Zone**, and click **Delete
   this repository**. That removes the issue, the pull request, the runs, and the stored secret too.
2. If you made the API key only for this demo, delete it in the Claude Console. Deleting the repository doesn't cancel the
   key.
3. If you don't use the Claude GitHub App anywhere else, open <https://github.com/settings/installations>, click
   **Configure** next to Claude, and uninstall it.
