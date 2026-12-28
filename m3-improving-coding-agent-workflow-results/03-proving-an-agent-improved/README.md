# Proving an agent improved

## What this demo shows

Compare two Claude Code pull requests for the same invoice tax bug. Check which files each pull request changed, what each GitHub Actions run reported, and which cases the new integration test covers.

## What you need

- Git 2.31 or later with your name and email set, GitHub CLI 2.3 or later, and a text editor. The demo uses Google Chrome 157.0.8103.79 or later.
- A GitHub account. The private repository's runs use your GitHub plan's included runner minutes, and extra minutes can cost money. [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- A [Claude Console](https://platform.claude.com) account with API credit and a key. Anthropic charges for the tokens both Claude Code runs use. [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing)

## Set up

1. Copy `files/invoice-api` to a place you can edit, including the hidden `.github` folder. Open a terminal in the copy. Sign in to GitHub.com over HTTPS and let GitHub CLI set up Git authentication. If you're already signed in, run `gh auth refresh --scopes workflow` instead.

   ```sh
   gh auth login --scopes workflow
   ```

2. Run each command in order. Leave `CLAUDE.md` uncommitted for the first run. On GitHub, check that the new repository is private, uses `main`, and has Issues and Actions turned on. Setting `show_full_output: true` in `.github/workflows/claude.yml` makes Claude Code's closing report visible in the logs.

   ```sh
   git init --initial-branch main
   git add --all -- ":(exclude)CLAUDE.md"
   git commit -m "Add the invoice-api service"
   gh repo create invoice-api --private --source . --push
   ```

3. Install the [Claude GitHub App](https://github.com/apps/claude) for `invoice-api` only. If the Claude GitHub App is installed already, add `invoice-api` to the app's selected repositories. Create an API key in Claude Console and paste the key at the secret prompt. [Claude Code setup](https://code.claude.com/docs/en/github-actions#manual-setup)

   ```sh
   gh secret set ANTHROPIC_API_KEY
   ```

4. Open a GitHub issue titled **Invoice tax is a cent short** with this body:

   ```text
   Some invoices charge a cent less tax than they should. INV-1042 (subtotal $103.10 at 8%) shows $8.24 tax, but it should be $8.25. Tax should round to the nearest cent.
   ```

   Comment `@claude fix this and make sure npm test passes`. When Claude Code finishes, click **Create PR** in Claude's comment to open a pull request, and leave the pull request open.

5. Read `CLAUDE.md`, then commit and push `CLAUDE.md` to `main`. Check that `CLAUDE.md` appears on `main` before opening the second issue.

   ```sh
   git add CLAUDE.md
   git commit -m "Add repository rules for Claude Code"
   git push
   ```

6. Open a second GitHub issue titled **Round invoice tax half up in rounding.js** with this body:

   ```markdown
   Invoice tax is cut off at the cent instead of rounded. INV-1042 (subtotal $103.10 at 8%) shows $8.24 tax, but it should be $8.25.

   **Scope:** change only `src/billing/rounding.js`, and add `tests/integration/rounding.test.js`.

   **Acceptance checks:**
   - `taxFor` rounds half up to the cent.
   - `tests/integration/rounding.test.js` checks `taxFor` against the invoices in `fixtures/invoices.json`.
   - `npm test` and `npm run test:integration` both pass.
   ```

   Comment `@claude fix this`. Open the second pull request from **Create PR** in Claude's reply, and leave the second pull request open.

## Steps

1. Open **Files changed** on each pull request. If the file list is hidden, click the file-tree button beside **All commits**. In the demo, the first pull request changed three files, including the shared `src/utils/currency.js`, and the second pull request changed only `src/billing/rounding.js` and added `tests/integration/rounding.test.js`. Check which files your two runs changed.
2. In **Actions**, open the successful run for each issue. Open the **claude** job, expand **Run Claude Code**, and search for `"result": "` (with the space after the colon). Both reports in the demo showed passing unit and integration tests. Check what each report says about the shared currency helper. [GitHub's log guide](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs)
3. On the second pull request's **Files changed** tab, choose **Split** from the diff settings gear. Read the old and new `src/billing/rounding.js` side by side. The demo's starting code cuts off the fractional cent through `roundToCent`, and the new code rounds half up to the cent inside `taxFor` with `Math.round` after trimming floating-point noise with `toPrecision(12)`.
4. Open `tests/integration/rounding.test.js` on the second pull request and compare the test's expected values with `fixtures/invoices.json`. The demo expects 8.25, 4.09, 22.19, and 1.22. The loop checks all four fixture invoices, leaving no case for a zero subtotal. In the demo's snapshot, the comment for INV-1060 calls 1.2155 an exact half cent, even though 1.2155 sits above the halfway point of 1.215.

If your changes differ, inspect [the first pull request snapshot](files/invoice-api-claude-issue-1-20261203-2036) and [the second pull request snapshot](files/invoice-api-claude-issue-3-20261203-2039), and compare either snapshot folder with `files/invoice-api`.

## Clean up

Delete your demo repository in **Settings → Danger Zone**, which removes the issues, pull requests, workflow runs, and repository secret. Delete the API key in Claude Console if you made the key for this exercise. If you installed the Claude GitHub App just for this exercise, uninstall the app from your GitHub account's installed apps.
