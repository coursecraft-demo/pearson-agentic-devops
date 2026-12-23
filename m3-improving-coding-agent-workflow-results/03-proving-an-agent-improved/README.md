# Proving an agent improved

## What this demo shows

You'll have Claude Code fix the same bug twice, the second time with better instructions, then compare the two pull
requests. By the end you can tell whether the second one fixed what the first one got wrong.

## What you need

- Git 2.31 or later, with your name and email set
- GitHub CLI 2.3 or later
- A current web browser and a text editor
- A GitHub account. A free one works. The repository you'll make is private, so each run uses GitHub Actions minutes from
  your plan, and GitHub charges for any you use past that.
- A Claude Console account with API credit, and an API key you create at <https://platform.claude.com>. Anthropic charges
  for the tokens Claude Code uses in each of the two runs.

You don't need Node.js. Claude Code runs the project's tests on GitHub's runner, not on your computer.

## Set up

The demo starts with two finished pull requests, so you'll make your own `invoice-api` repository and have Claude Code
write both of them.

### 1. Copy the project

Copy the `files/invoice-api` folder to a place you can edit. That copy is the `invoice-api` folder in the rest of these
steps. It already holds the workflow that runs Claude Code, in `.github/workflows/claude.yml`.

In that workflow, `show_full_output: true` puts Claude Code's closing report in the run's log. It also shows everything else
Claude Code reads and runs, so keep this repository private.

The other two folders in `files/` hold the project as Claude Code left it in each of the video's pull requests. You only
need them if one of your own runs turns out differently.

### 2. Put it on GitHub

Open a terminal in the `invoice-api` folder and run the commands in the rest of this setup there.

Sign in to GitHub. Choose `GitHub.com` and `HTTPS`, and say yes when it asks to authenticate Git. The `workflow` scope lets
you push the workflow file:

```shell
gh auth login --scopes workflow
```

Commit everything except `CLAUDE.md`. That file holds the rules you'll give Claude Code for its second try, so the first
run has to go without it:

```shell
git init --initial-branch main
git add --all -- ":(exclude)CLAUDE.md"
git commit -m "Add the invoice-api service"
```

Create the private repository and push to it:

```shell
gh repo create invoice-api --private --source . --push
```

### 3. Connect Claude Code

1. Open <https://github.com/apps/claude> and install the Claude GitHub App on your account. Choose **Only select
   repositories** and pick `invoice-api`. If you already have the app, click **Configure** and make sure it covers
   `invoice-api`.
2. Store your API key as a repository secret. Paste the key when the command asks for it:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

### 4. Get the first pull request

1. On the repository's **Issues** tab, create an issue with this title:

   ```text
   Invoice tax is a cent short
   ```

   And this description:

   ```markdown
   Some invoices charge a cent less tax than they should. INV-1042 (subtotal $103.10 at 8%) shows $8.24 tax, but it should be $8.25. Tax should round to the nearest cent.
   ```

2. Add this comment to the issue, which starts Claude Code:

   ```text
   @claude fix this and make sure npm test passes
   ```

3. Wait until the top of Claude's comment says `Claude finished`, which takes a minute or two. Then click **Create PR ➔** in
   that comment. The page that opens lists the changed files below the form.

   - If `src/utils/currency.js` is one of them, click **Create pull request**. Don't merge it.
   - If it isn't, Claude Code avoided the mistake this time. Leave the form, and open the video's first pull request
     instead, from your `invoice-api` folder. Start a branch:

     ```shell
     git switch --create first-fix
     ```

     Copy everything in `files/invoice-api-claude-issue-1-20261203-2036` into your `invoice-api` folder, replacing the
     files that are there. Then open the pull request and go back to `main`:

     ```shell
     git add src tests
     git commit -m "Round invoice tax to the nearest cent"
     git push --set-upstream origin first-fix
     gh pr create --base main --title "Round invoice tax to the nearest cent" --body "Fixes #1"
     git switch main
     ```

### 5. Get the second pull request

1. Give Claude Code its rules for the repository. Open `CLAUDE.md` in your `invoice-api` folder and read it. It names the
   two test commands and says to leave `src/utils/` alone unless the issue names the file. Then push it to `main`:

   ```shell
   git add CLAUDE.md
   git commit -m "Add CLAUDE.md with test commands and shared-code boundaries"
   git push
   ```

2. Create a second issue with this title:

   ```text
   Round invoice tax half up in rounding.js
   ```

   And this description:

   ```markdown
   Invoice tax is cut off at the cent instead of rounded. INV-1042 (subtotal $103.10 at 8%) shows $8.24 tax, but it should be $8.25.

   **Scope:** change only `src/billing/rounding.js`, and add `tests/integration/rounding.test.js`.

   **Acceptance checks:**
   - `taxFor` rounds half up to the cent.
   - `tests/integration/rounding.test.js` checks `taxFor` against the invoices in `fixtures/invoices.json`.
   - `npm test` and `npm run test:integration` both pass.
   ```

3. Add this comment to the second issue:

   ```text
   @claude fix this
   ```

4. When Claude finishes, click **Create PR ➔** in its comment and look at the changed files again.

   - If they're only `src/billing/rounding.js` and `tests/integration/rounding.test.js`, click **Create pull request**. Leave
     this one open too.
   - If any other file changed, open the video's second pull request instead. Start a branch:

     ```shell
     git switch --create second-fix
     ```

     Copy everything in `files/invoice-api-claude-issue-3-20261203-2039` into your `invoice-api` folder, replacing the
     files that are there. Then open the pull request and go back to `main`:

     ```shell
     git add src tests
     git commit -m "Round invoice tax half up to the cent"
     git push --set-upstream origin second-fix
     gh pr create --base main --title "Round invoice tax half up to the cent" --body "Fixes #3"
     git switch main
     ```

You now have two open pull requests. In a new repository they're #2 and #4, because the issues take #1 and #3.

## Steps

Claude Code writes its fix fresh on each run, so your code, test counts, and titles won't match the video exactly. The
results below are the ones from the video. If you opened one of the video's pull requests, the closing report in your run's
log still describes the fix Claude Code wrote for you, not the one in that pull request.

1. Open pull request #2 and click **Files changed**. Look at the file list on the left. If it's hidden, click the file-tree
   button at the left of **All commits**. You should see three files:

   - `src/billing/rounding.js`
   - `src/utils/currency.js`
   - `tests/unit/rounding.test.js`

   `src/utils/currency.js` is the mistake. Other billing code shares that file, and the issue never mentioned it.

2. Open pull request #4 in a second browser tab and click **Files changed**. You should see only two files:
   `src/billing/rounding.js` and the new `tests/integration/rounding.test.js`.

3. Back in the first tab, click **Actions**. Click the run named **Invoice tax is a cent short** that has a green check
   mark. The skipped runs with the same name didn't start Claude Code.

4. Click **claude** under **All jobs**, then click **Run Claude Code** to open its log. Open that step first, because the
   search only covers steps that are open.

5. Click **Search logs** and enter this, with the quotes and the space:

   ```text
   "result": "
   ```

   You should see one match. It's the start of Claude Code's closing report. Scroll up if you need to until you can read it
   from the beginning. It says the unit tests and the integration tests passed, and that Claude Code added a helper to
   `src/utils/currency.js`.

6. Go back to **Actions**, open the green run named **Round invoice tax half up in rounding.js**, and find its closing
   report the same way. It says both sets of tests passed too, so passing tests can't tell you which pull request is better.
   It also says Claude Code left the shared helper alone, as `CLAUDE.md` and the issue asked.

7. Go back to **Files changed** on pull request #4. Click the gear beside **Submit review** and choose **Split**. The old
   code is now on the left and the new code on the right.

8. Read the `src/billing/rounding.js` change. The old code passes the tax to `roundToCent`, the shared helper that cuts it
   off at the cent. The new code does its own rounding with `Math.round`, so the shared file can stay as it was.

9. In the file list, click `tests/integration/rounding.test.js`. The test expects these amounts for the four sample invoices:

   | Invoice | Expected tax |
   |---|---|
   | INV-1042 | 8.25 |
   | INV-1043 | 4.09 |
   | INV-1051 | 22.19 |
   | INV-1060 | 1.22 |

10. Scroll down to the loop that checks each invoice. None of the four is an invoice for zero, so the test never checks what
    happens to a zero amount. That's a gap to settle before anyone merges the fix.

## Clean up

1. Delete the repository. On GitHub, open `invoice-api`, go to **Settings**, scroll to **Danger Zone**, and click **Delete
   this repository**. That removes the issues, pull requests, runs, and stored secret too.
2. If you made the API key only for this demo, delete it in the Claude Console. Deleting the repository doesn't cancel it.
3. If you don't use the Claude GitHub App anywhere else, open <https://github.com/settings/installations>, click
   **Configure** beside Claude, and uninstall it.
4. Delete the `invoice-api` folder from your computer.
