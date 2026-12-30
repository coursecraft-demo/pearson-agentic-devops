# Configuring PR summaries

## What this demo shows

You'll configure Claude Code in GitHub Actions to open pull requests with three summary sections: what changed, which checks ran, and what needs human review. Then you'll verify each claim against the code diff and the separate test logs.

## What you need

- Git 2.31 or later, with your name and email configured
- GitHub CLI (`gh`) 2.3 or later
- Google Chrome, or another current web browser
- Node.js 18 or later (optional: only if you want to run the tests on your computer; the **Tests** workflow runs Node.js 24 on GitHub)
- A GitHub account. The repository you make is private, so workflow runs use GitHub Actions minutes from your plan, and GitHub charges for minutes past your plan's allowance.
- A Claude Console account with API credit, and an API key from <https://platform.claude.com>. Anthropic charges for the tokens Claude Code uses on each run (Claude Code runs twice in the steps below).

## Set up

You'll create a private `invoice-api-pr-summaries` repository holding a small billing service, one open issue, zero pull requests, and zero workflow runs. The commands work in Bash, Zsh, and PowerShell.

### 1. Copy the project

Copy the `files/invoice-api` folder to a place you can edit. Your copy includes a `.github` folder holding `.github/workflows/claude.yml` and `.github/workflows/tests.yml`. Your file manager may hide `.github` because the name starts with a dot.

### 2. Push the repository to GitHub

Open a terminal inside your copy of `invoice-api` and run every setup command there.

Sign in to GitHub with the `workflow` scope so Git can push workflow files. Choose `GitHub.com` and `HTTPS`, and answer yes when GitHub CLI offers to authenticate Git.

```shell
gh auth login --scopes workflow
```

Initialize Git on `main` and commit the files:

```shell
git init --initial-branch main
```

```shell
git add --all
```

```shell
git commit -m "Add invoice-api service, tests, CLAUDE.md, and Claude Code workflow"
```

Create a private repository on GitHub and push `main` (if you already have a repository named `invoice-api-pr-summaries`, delete or rename the existing repository first, or pick a different name and keep using the new name):

```shell
gh repo create invoice-api-pr-summaries --private --source . --push
```

You should see the new repository URL and `main` pushed to GitHub.

Turn GitHub Actions off while you open issue #1 so zero workflow runs exist before you start:

```shell
gh api --method PUT "repos/{owner}/{repo}/actions/permissions" -F enabled=false
```

Type `{owner}` and `{repo}` exactly as shown. GitHub CLI fills both values from the current repository.

### 3. Open issue #1

On GitHub, open `invoice-api-pr-summaries`, go to **Issues**, and click **New issue**. Create the issue with this title:

```text
Invoice tax is a cent short
```

And this body:

```markdown
INV-1043 (subtotal $56.35 at 7.25%) shows $4.08 tax instead of $4.09.
Update `taxFor` in `src/billing/rounding.js` to round half up to the nearest cent.
```

GitHub creates open issue #1 with no comments. Leave issue #1 empty of comments until the Steps section.

### 4. Connect Claude and turn on Actions

1. Open <https://github.com/apps/claude> and install the Claude GitHub App on your GitHub account. Choose **Only select repositories** and pick `invoice-api-pr-summaries`. If the app is already installed on your account, click **Configure** and add `invoice-api-pr-summaries`.

2. Store your Claude API key as a repository secret. Paste your key when GitHub CLI prompts for the value:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

   You should see `Set Actions secret ANTHROPIC_API_KEY`.

3. Turn GitHub Actions back on:

   ```shell
   gh api --method PUT "repos/{owner}/{repo}/actions/permissions" -F enabled=true -f allowed_actions=all
   ```

   Open the **Actions** tab for `invoice-api-pr-summaries` in your browser. If GitHub shows **Enable Actions on this repository**, click **Enable Actions on this repository**. (New private repositories can block workflow runs until a person clicks **Enable Actions on this repository** in the browser, even when the API reports `enabled: true`.)

Confirm the starting state: `main` is the only branch with one commit, issue #1 is open with zero comments, zero pull requests exist, and **Actions** shows zero runs.

## Steps

1. Open issue #1 (**Invoice tax is a cent short**), paste the comment below into the comment box, and click **Comment**:

   ```text
   @claude Please fix this issue.
   ```

   Your comment appears right under the issue text. Without reloading, Claude posts a reply below your comment with a **View job run** link.

2. Click **View job run** in Claude's reply. (Open the run from **View job run** instead of the **Actions** list, because Claude's own reply starts a second **Claude Code** run that ends as **Skipped** and pushes your run farther down the list.) The **Claude Code** run opens with **Status** set to **In progress**. Wait without reloading until **Status** changes to **Success**.

3. Return to issue #1. Claude's finished reply shows a `claude/issue-1-...` branch name and a **Create PR** link. Click **Create PR**. GitHub opens the **Open a pull request** form with the title and description already filled in.

4. Scroll through the filled-in description. The text explains the rounding fix and says unit and integration tests pass, with no test counts and nothing flagged for a reviewer to decide. Leave the **Open a pull request** form unsubmitted so `main` stays unfixed.

5. Open **Code**, open `.github/workflows/claude.yml`, and click the pencil icon to edit the file in GitHub's web editor. Turning on **Soft wrap** and closing the help panel makes the long line easier to read. Click at the end of line 37 (`anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}`) and press Enter. Line 38 opens indented under `anthropic_api_key`.

   Type the three lines below with no leading spaces, because the web editor indents each new line automatically. First, type line 38 and press Enter:

   ```yaml
   claude_args: |
   ```

   Line 39 opens indented two spaces farther in under `claude_args`. Next, type line 39 and press Enter. Keep the opening words `Instead of posting a Create a PR link`; without those opening words, Claude Code can post only a **Create PR** link even with `Bash(gh pr:*)` allowed:

   ```text
   --append-system-prompt "Instead of posting a Create a PR link, run gh pr create after pushing to open the pull request yourself. Use three sections: What changed, Checks run, and Needs human review (edge cases to check)."
   ```

   Line 40 opens aligned under `--append-system-prompt`. Type line 40:

   ```text
   --allowedTools "Bash(gh pr:*)"
   ```

   Check that `claude_args: |` aligns directly under `anthropic_api_key` and both option lines sit two spaces farther in.

6. Press Command-S (Ctrl-S on Windows or Linux) or click **Commit changes...**, keep **Commit directly to the main branch** selected, and click **Commit changes**. GitHub opens `.github/workflows/claude.yml` on `main` with the new commit message above the 40-line file.

7. Open the repository's **Branches** page (refresh the page if already open). Under **Active branches**, locate the first run's `claude/issue-1-...` branch, scroll the table right if needed to show the trash icon, and click the trash icon. The branch row turns gray with a restore arrow, leaving only `main` active.

8. Return to issue #1 and delete both comments from the first run so the thread starts fresh. Click the three-dot menu on Claude's reply, click **Delete**, and click **Delete** in the confirmation dialog. Repeat the same steps for your `@claude Please fix this issue.` comment. Both comments disappear, leaving GitHub's notice saying you deleted a comment from `claude`.

9. Post the same comment on issue #1 again:

   ```text
   @claude Please fix this issue.
   ```

   Only the workflow edit changed on `main` between the two requests. When Claude replies with **View job run**, click **View job run**. A new **Claude Code** run opens on your workflow-edit commit with **Status** set to **In progress**, then changes to **Success**. Wait about 20 more seconds so the **Tests** workflow triggered by the new pull request can finish.

10. Click **Pull requests** in the repository navigation bar. One open pull request created by `claude[bot]` should appear with a green **1/1** check indicator, with nobody clicking **Create PR**.

11. Click the first word of the pull request title to open the pull request (clicking near the middle can rest on the branch name tooltip and cover the tabs). Scroll through the description and verify all three sections appear:

    - **What changed**: explains the rounding fix in `src/billing/rounding.js` and notes the shared `roundToCent` helper in `src/utils/currency.js` stayed unchanged.
    - **Checks run**: reports `npm test` and `npm run test:integration` with pass counts (for example, 5 unit tests and 2 integration tests passing).
    - **Needs human review (edge cases to check)**: lists edge cases for a person to decide, including how negative amounts on refunds round.

12. Click **Files changed** and scroll to `src/billing/rounding.js`. Verify the `roundToCent` call is gone and `taxFor` rounds to the nearest cent (for example, using `Math.round`), matching **What changed**.

13. Click **Checks**, click **Tests** in the sidebar, and click **test** under **All jobs**. Expand **Integration tests** first, then expand **Unit tests** so **Unit tests** stays put while expanding. Scroll to the `tests`, `pass`, and `fail 0` lines in each log and verify both pass counts match the numbers in **Checks run**.

14. Return to the pull request description and read the refund item under **Needs human review (edge cases to check)**. Then open **Files changed**, find the `Math.round` line in `src/billing/rounding.js`, and click the line number next to the `Math.round` line to highlight the code in yellow. Compare the highlighted code with the refund item:

    - In the video, Claude Code wrote `Math.sign(cents) * Math.round(Math.abs(cents))`, which rounds a negative half cent (-0.005) to minus one cent (-0.01).
    - If your line calls `Math.round(cents)` without `Math.sign` and `Math.abs`, a negative half cent rounds to zero instead.

    A reviewer can now decide whether refunds should round the way your code does.

Live Claude Code runs pick their own branch name, pull request title, run duration, test counts, wording, and exact rounding code, so your run's details can differ from the video.

## Clean up

1. Delete the `invoice-api-pr-summaries` repository on GitHub. Open **Settings**, scroll to **Danger Zone**, and click **Delete this repository**. Deleting the repository removes the issues, pull requests, branches, workflow runs, and the stored `ANTHROPIC_API_KEY` secret.
2. If you created your API key only for this demo, delete the key in Claude Console at <https://platform.claude.com>. Deleting the repository doesn't cancel the API key.
3. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, click **Configure** next to Claude, and uninstall the app.
