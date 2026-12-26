# Proving an agent improved

## What this demo shows

Compare two Claude Code pull requests for the same invoice tax bug. Check what each one changed, what its run reported, and which cases the new test covers.

## What you need

- Git 2.31 or later with your name and email set, GitHub CLI 2.3 or later, and a text editor. The demo uses Google Chrome 157.0.8103.79 or later.
- A GitHub account. The private repo's runs use your plan's included runner minutes. Extra minutes can incur charges. [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- A [Claude Console](https://platform.claude.com) account with API credit and a key. Anthropic charges for the tokens used by both runs. [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing)

## Set up

1. Copy `files/invoice-api` to a place you can edit, including its hidden `.github` folder. Open a terminal in the copy. Sign in to GitHub.com over HTTPS and let GitHub CLI set up Git authentication. If you're already signed in, use the `gh auth refresh --scopes workflow` command instead.

   ```sh
   gh auth login --scopes workflow
   ```

2. Run each line in order. Leave `CLAUDE.md` uncommitted for the first run. On GitHub, check that the new repo is private, uses `main`, and has Issues and Actions available. `show_full_output: true` in the shipped workflow makes Claude's report visible in the logs.

   ```sh
   git init --initial-branch main
   git add --all -- ":(exclude)CLAUDE.md"
   git commit -m "Add the invoice-api service"
   gh repo create invoice-api --private --source . --push
   ```

3. Install the [Claude GitHub App](https://github.com/apps/claude) for `invoice-api` only. If it's installed already, add `invoice-api` to its selected repositories. Create an API key in Claude Console and paste it at the secret prompt. [Claude Code setup](https://code.claude.com/docs/en/github-actions#manual-setup)

   ```sh
   gh secret set ANTHROPIC_API_KEY
   ```

4. Open an issue titled **Invoice tax is a cent short** with this body.

   ```text
   Some invoices charge a cent less tax than they should. INV-1042 (subtotal $103.10 at 8%) shows $8.24 tax, but it should be $8.25. Tax should round to the nearest cent.
   ```

   Comment `@claude fix this and make sure npm test passes`. When Claude reports that it finished, use **Create PR** in its comment to open a pull request. Leave it open.

5. Read `CLAUDE.md`, then commit and push it to `main`. Check that the file appears on `main` before opening the next issue.

   ```sh
   git add CLAUDE.md
   git commit -m "Add repository rules for Claude Code"
   git push
   ```

6. Open another issue titled **Round invoice tax half up in rounding.js** with this body.

   ```markdown
   Invoice tax is cut off at the cent instead of rounded. INV-1042 (subtotal $103.10 at 8%) shows $8.24 tax, but it should be $8.25.

   **Scope:** change only `src/billing/rounding.js`, and add `tests/integration/rounding.test.js`.

   **Acceptance checks:**
   - `taxFor` rounds half up to the cent.
   - `tests/integration/rounding.test.js` checks `taxFor` against the invoices in `fixtures/invoices.json`.
   - `npm test` and `npm run test:integration` both pass.
   ```

   Comment `@claude fix this`. Open the second pull request from Claude's reply and leave it open.

## Steps

1. Open **Files changed** on each PR. If the list is hidden, click the file-tree button beside **All commits**. In the demo the first PR changed three files, including the shared `src/utils/currency.js`. The second changed only `src/billing/rounding.js` and added `tests/integration/rounding.test.js`. Check what your two runs actually touched.
2. In **Actions**, open the successful run for each issue. Open the **claude** job, expand **Run Claude Code**, and search for `"result": "` (including the space). The demo's reports both showed passing unit and integration tests. Check each report for what it says about the shared currency helper. [GitHub's log guide](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs)
3. On the second PR's **Files changed** tab, choose **Split** from the diff settings gear. Read the old and new `rounding.js` side by side. The demo's base code cut off the fractional cent through `roundToCent`. The new code rounded to the nearest cent inside `taxFor` with `Math.round`.
4. Open `tests/integration/rounding.test.js` on the second PR. Compare its expected values with the inputs in `fixtures/invoices.json`. The demo expects 8.25, 4.09, 22.19, and 1.22. The loop checks those four invoices. There’s no case for a zero subtotal in that test.

If your changes differ, see the demo's versions in [the first PR snapshot](files/invoice-api-claude-issue-1-20261203-2036) and [the second PR snapshot](files/invoice-api-claude-issue-3-20261203-2039). Compare either folder with the original `files/invoice-api`.

## Clean up

Delete your demo repository in **Settings → Danger Zone**. That removes the issues, PRs, runs, and repository secret. Delete the API key in Claude Console if you made it for this demo. If the Claude GitHub App was installed just for this exercise, uninstall it from your GitHub account's installed apps.
