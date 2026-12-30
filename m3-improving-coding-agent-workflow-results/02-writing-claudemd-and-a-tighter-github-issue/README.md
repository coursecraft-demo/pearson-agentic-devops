# Writing CLAUDE.md and a tighter GitHub issue

## What this demo shows

You'll put the rules every Claude Code run needs in one `CLAUDE.md` file on `main`, then write a GitHub issue that covers only the task. Claude's comment on the second run reports both test commands passing and the shared money helpers left unchanged.

## What you need

- Git 2.31 or later, with your name and email set
- GitHub CLI 2.40 or later, signed in with `gh auth login`. Choose HTTPS, and answer yes when `gh` asks to authenticate Git, so Git and Cursor can push without another sign-in.
- Cursor 1.0 or later, signed in to a Cursor account. The free plan is enough, because you only use the editor.
- Google Chrome, or another browser, signed in to GitHub
- Node.js 22 or later, if you want to run the tests on your own computer
- A GitHub account
- A Claude Console account at https://platform.claude.com, with an API key and credits. Anthropic charges for the tokens each Claude Code run uses.

GitHub Actions runs Claude Code. In a private repository, each run uses minutes from your GitHub plan's monthly allowance, and GitHub bills for minutes past that allowance.

## Set up

1. Copy the `files/invoice-api` folder to a place you can edit, and open a terminal in that copy.
2. Make the copied `invoice-api` folder a Git repository with one commit on `main`:

   ```bash
   git init -b main
   ```

   ```bash
   git add --all
   ```

   ```bash
   git commit -m "Add the invoice-api service"
   ```

3. Create a private repository named `invoice-api-preview` on GitHub and push `main` to `invoice-api-preview`:

   ```bash
   gh repo create invoice-api-preview --private --source . --remote origin --push
   ```

   You should see the new repository's address, then `main` pushed to `invoice-api-preview`.

4. Store your Claude API key as the repository secret the workflow reads, and paste the key at the `gh` prompt:

   ```bash
   gh secret set ANTHROPIC_API_KEY --repo <your GitHub username>/invoice-api-preview
   ```

   You should see `Set Actions secret ANTHROPIC_API_KEY`.

5. Install the Claude GitHub App from https://github.com/apps/claude. Choose **Only select repositories**, pick `invoice-api-preview`, and install the Claude GitHub App.
6. Open the repository's **Actions** tab on GitHub. If the tab shows an **Enable Actions on this repository** button, click that button.
7. Open the first issue, which gives one wrong invoice and names no file:

   ```bash
   gh issue create --title "Invoice tax is a cent short" --body 'Some invoices charge a cent less tax than they should. INV-1042 (subtotal $103.10 at 8%) shows $8.24 tax, but it should be $8.25. Tax should round to the nearest cent.'
   ```

   You should see the address of issue #1.

8. Ask Claude to fix issue #1:

   ```bash
   gh issue comment 1 --body "@claude fix this and make sure npm test passes"
   ```

   You should see the address of your comment on issue #1.

9. Open issue #1 on GitHub and wait about a minute. Claude's comment appears under your comment and changes to "Claude finished". Claude writes a new comment on each run, so the wording differs from the demo's, but most runs report the tax fix and a new `roundToNearestCent` helper in the shared file `src/utils/currency.js`. Click **Create PR** in Claude's comment and create the pull request, so pull request #2 is open before you start.

   If Claude leaves `src/utils/currency.js` unchanged on the first run, delete `invoice-api-preview` as shown in **Clean up** step 1. Then remove the deleted repository's address from your local copy, and repeat steps 3 to 9:

   ```bash
   git remote remove origin
   ```

10. In Cursor, open the Command Palette (Command-Shift-P, or Ctrl-Shift-P on Windows and Linux), run **Preferences: Open User Settings (JSON)**, and add these three settings right after the opening brace (omit the last comma if your settings file has no other entries), so that Commit takes every change and Sync Changes pushes without asking first:

    ```json
    "git.enableSmartCommit": true,
    "git.confirmSync": false,
    "git.autofetch": true,
    ```

To run the unit tests on your own computer, run this command in the `invoice-api` folder:

```bash
npm test
```

Both unit tests pass, because neither unit test catches the tax bug.

## Steps

1. On issue #1, read Claude's finished comment. In most runs, the comment says INV-1042 now gets $8.25 tax, that Claude added `roundToNearestCent` to `src/utils/currency.js`, and that the discount code uses `src/utils/currency.js` too.
2. Open the `invoice-api` folder in Cursor. In the Explorer, click the **New File** icon, name the file `CLAUDE.md` at the root of the folder, and add this text:

   ```markdown
   # invoice-api

   ## Test commands
   - `npm test` runs the unit tests.
   - `npm run test:integration` runs the integration tests against real invoice fixtures.

   Run both before you push a change.

   ## Boundaries
   - `src/utils/` holds money helpers shared by billing, discounts and refunds. Leave it unchanged unless the issue names the file.
   ```

3. Save the file. Open **Source Control**, where `CLAUDE.md` is the one change, and type this commit message:

   ```text
   Add CLAUDE.md with test commands and shared-code boundaries
   ```

   Click **Commit**, then **Sync Changes**. When the **Sync Changes** button and the waiting commit count are gone, `CLAUDE.md` is on `main`.

4. On GitHub, open a new issue in `invoice-api-preview`. Give the new issue this title:

   ```text
   Round invoice tax half up in rounding.js
   ```

   and this description:

   ```markdown
   Invoice tax is cut off at the cent instead of rounded. INV-1042 (subtotal $103.10 at 8%) shows $8.24 tax, but it should be $8.25.

   **Scope:** change only `src/billing/rounding.js`, and add `tests/integration/rounding.test.js`.

   **Acceptance checks:**
   - `taxFor` rounds half up to the cent.
   - `tests/integration/rounding.test.js` checks `taxFor` against the invoices in `fixtures/invoices.json`.
   - `npm test` and `npm run test:integration` both pass.
   ```

   GitHub may show a "Potential duplicate" notice naming the first issue. Click **Create**. The new issue shows the title, the Scope line, and three acceptance checks, and doesn't mention `src/utils/`.

5. Comment on the new issue:

   ```text
   @claude fix this
   ```

6. Wait on the issue page without reloading while Claude Code runs in GitHub Actions. Claude's comment appears and changes in place to "Claude finished", with every checklist item ticked, `npm test` and `npm run test:integration` among them.
7. Read Claude's finished comment. Claude's wording differs from run to run, but the comment should report both test commands passing, INV-1042 showing $8.25 tax, and only `src/billing/rounding.js` and `tests/integration/rounding.test.js` changed. The comment should also report `src/utils/currency.js` unchanged, giving two reasons: the `CLAUDE.md` rule about `src/utils/`, and a discount test that relies on the shared helper. The demo stops on Claude's second comment. If you want to review the diff as a pull request on GitHub, click **Create PR** in Claude's comment.

## Clean up

1. Let `gh` delete repositories, then delete `invoice-api-preview`. Deleting `invoice-api-preview` also removes the secret, issues, pull requests, and workflow runs:

   ```bash
   gh auth refresh -h github.com -s delete_repo
   ```

   ```bash
   gh repo delete <your GitHub username>/invoice-api-preview --yes
   ```

2. On GitHub, open **Settings**, then **Applications**, and on the **Installed GitHub Apps** tab click **Configure** next to Claude. Uninstall the Claude GitHub App, or remove `invoice-api-preview` from the selected repositories if you keep the app for other repositories.
3. If you made the API key only for this demo, delete the API key in the Claude Console.
