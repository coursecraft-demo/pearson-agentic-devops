# Configuring PR summaries

## What this demo shows

You'll set up Claude Code to open its own pull requests and describe each one in three sections: what changed, which checks
ran, and what still needs a person. Then you'll check one of those descriptions against the code and the test results.

## What you need

- Git 2.31 or later, with your name and email set
- GitHub CLI (`gh`) 2.3 or later
- A web browser
- A GitHub account. The repository you'll make is private, so its workflow runs use the GitHub Actions minutes in your
  plan, and GitHub charges for any you use past that.
- A Claude Console account with API credit, and an API key from <https://platform.claude.com>. Anthropic charges for the
  tokens Claude Code uses each time it runs.

You don't need Node.js. The tests run on GitHub, not on your computer.

## Set up

You'll make your own `invoice-api` repository, a small billing service, with two issues and one pull request already in it.
The commands work in Bash, Zsh, and PowerShell.

### 1. Copy the project

Copy the whole `files/invoice-api` folder to a place you can edit. It includes a `.github` folder, which holds the two
workflows. Your computer may hide that folder because its name starts with a dot.

### 2. Push it to GitHub

Open a terminal in your copy of the `invoice-api` folder, and run every command in this setup there.

Sign in to GitHub first. Choose `GitHub.com` and `HTTPS`, and answer yes when it offers to authenticate Git. The `workflow`
scope lets you push workflow files.

```shell
gh auth login --scopes workflow
```

Commit the files:

```shell
git init --initial-branch main
git add --all
git commit -m "Add the invoice-api service"
```

Create the private repository and push to it. If you already have an `invoice-api` repository on GitHub, delete or rename
that one first:

```shell
gh repo create invoice-api --private --source . --push
```

Turn GitHub Actions off while you add the issues and the first pull request, so that pull request starts with no checks:

```shell
gh api --method PUT "repos/{owner}/{repo}/actions/permissions" -F enabled=false
```

Type `{owner}` and `{repo}` exactly as shown. The GitHub CLI fills them in for you.

### 3. Add the first issue

On GitHub, open your `invoice-api` repository, go to **Issues**, and create an issue with this title:

```text
Cap percentage discounts at 100%
```

And this description:

```markdown
Percentage discounts above 100% produce a negative invoice subtotal. Cap percentage discounts at 100%.
```

It becomes issue #1.

### 4. Open the pull request with the short description

Make a branch for the discount fix:

```shell
git switch --create claude/issue-1-20261221-0100
```

The `files/invoice-api-claude-issue-1-20261221-0100` folder holds the project with the discount fix in it. Copy these two
files from there to the same paths in your copy of `invoice-api`, replacing the ones you have:

- `src/billing/discounts.js`
- `tests/unit/discounts.test.js`

Commit and push the branch:

```shell
git add --all
git commit -m "Cap percentage discounts at 100%"
git push --set-upstream origin claude/issue-1-20261221-0100
```

Open the pull request, with a description that says very little:

```shell
gh pr create --base main --title "Cap percentage discounts at 100%" --body "Capped percentage discounts at 100%.

Addresses #1."
```

It becomes pull request #2.

### 5. Add the second issue

Create another issue on GitHub, with this title:

```text
Invoice tax is a cent short
```

And this description:

```markdown
INV-1043 (subtotal $56.35 at 7.25%) shows $4.08 tax instead of $4.09.
Update `taxFor` in `src/billing/rounding.js` to round half up to the nearest cent.
```

It becomes issue #3. Don't comment on it yet.

### 6. Connect Claude

1. Open <https://github.com/apps/claude> and install the Claude GitHub App on your account. Choose **Only select
   repositories** and pick `invoice-api`. If you already have the app, click **Configure** instead and make sure it covers
   `invoice-api`.

2. Turn GitHub Actions back on:

   ```shell
   gh api --method PUT "repos/{owner}/{repo}/actions/permissions" -F enabled=true -f allowed_actions=all
   ```

   Then open the repository's **Actions** tab. If you see **Enable Actions on this repository**, click it.

3. Store your API key as a repository secret. Paste the key when the command asks for it:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

## Steps

1. In your repository on GitHub, click **Pull requests** and open **Cap percentage discounts at 100%**. The description is
   two lines. It doesn't say which files changed, whether any tests ran, or what to look at closely.

2. Click **Code**, open `.github/workflows/claude.yml`, and click the pencil to edit it. Scroll to the end. The
   `Run Claude Code` step has an API key and no other settings.

3. Click at the end of the `anthropic_api_key` line and press Enter. The editor indents the new line for you, so add each of
   these without any extra spaces. Start with this one, then press Enter:

   ```yaml
   claude_args: |
   ```

   Add your request to Claude Code's built-in instructions, then press Enter:

   ```text
   --append-system-prompt "Instead of posting a Create a PR link, run gh pr create after pushing to open the pull request yourself. Use three sections: What changed, Checks run, and Needs human review (edge cases to check)."
   ```

   Allow any command that starts with `gh pr`:

   ```text
   --allowedTools "Bash(gh pr:*)"
   ```

   `claude_args` should line up with `anthropic_api_key` above it, and the other two lines should sit two spaces further in.

4. Click **Commit changes...**, keep **Commit directly to the main branch** selected, and click **Commit changes**.

5. Click the commit message above the file. The commit should show one changed file with your three new lines in green.

6. Click **Issues**, open **Invoice tax is a cent short**, and add this comment. It asks only for the fix, because the
   workflow file already asks for the summary.

   ```text
   @claude Please fix this issue.
   ```

7. Click **Actions** and open the **Invoice tax is a cent short** run that you started. Wait for its status to change from
   **In progress** to **Success**, which takes a minute or two. You may also see a skipped run with the same name. Claude's
   own reply on the issue set that one off, and it was skipped because the reply doesn't mention `@claude`.

8. Click **Pull requests**. There's a new pull request from Claude, and you didn't have to click a link to create it.

9. Open the new pull request and read its description. You should see all three sections:

   - **What changed** says how `taxFor` in `src/billing/rounding.js` rounds now.
   - **Checks run** lists `npm test` and `npm run test:integration` with their results.
   - **Needs human review (edge cases to check)** lists cases for you to decide, such as how to round tax on a refund.

10. Click **Files changed** and compare the code with **What changed**. `taxFor` in
    `src/billing/rounding.js` should round to the nearest cent, the way the description says.

11. Click **Checks**. If the **Tests** workflow is still running, give it a few seconds. Then click **Tests** and the
    **test** job. Open **Unit tests** and scroll to the totals. The `pass` count
    should match the one **Checks run** gives for `npm test`, with `fail 0`.

12. Open **Integration tests** and compare its totals with `npm run test:integration` the same way.

Claude writes the fix and the description fresh on each run, so your code, wording, review items, and unit test count can
differ from the video.

## Clean up

1. Delete the repository. On GitHub, open `invoice-api`, go to **Settings**, scroll to **Danger Zone**, and click **Delete
   this repository**. That removes the issues, the pull requests, the runs, and the stored secret too.
2. If you made the API key only for this demo, delete it in the Claude Console. Deleting the repository doesn't cancel the
   key.
3. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, click
   **Configure** next to Claude, and uninstall it.
