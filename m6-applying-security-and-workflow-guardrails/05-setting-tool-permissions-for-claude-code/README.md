# Setting tool permissions for Claude Code

## What this demo shows

You'll set deny rules, a permission mode, and an allowed test command for Claude Code in a GitHub Actions workflow, then run a shipment-error repair from a GitHub issue. You'll also run a manual check workflow to confirm Claude Code refuses disallowed file reads, edits, and commands.

## What you need

- Git 2.31 or later
- Node.js 22.0 or later
- npm 10.0 or later
- Google Chrome (or another modern web browser)
- GitHub CLI 2.0 or later (optional, if you prefer creating the secret, variable, label, or issue from a terminal; the steps below use the GitHub web interface)
- A GitHub account with GitHub Actions available on private repositories
- An Anthropic API account with API credit for Claude Code

Cost: Anthropic charges per token for each Claude Code run in GitHub Actions (both the issue repair run and the manual check run use your API key). GitHub counts private-repository workflow runs against your GitHub plan's included GitHub Actions minutes and charges for minutes beyond the plan's allowance.

## Set up

1. Copy the `files/parcel-api` folder to a working folder you can edit on your computer. The starter folder already holds the sample route, test, `package.json`, `README.md`, `.gitignore`, `CLAUDE.md`, `before.md`, `audit-permissions.py`, and both GitHub Actions workflows (`.github/workflows/claude.yml` and `.github/workflows/permission-checks.yml`).
2. Confirm the starter test passes by opening a terminal in your local `parcel-api` folder and running:

   ```bash
   npm test
   ```

   Node.js should report one passing test and zero failures (`tests 1`, `pass 1`, `fail 0`).
3. On GitHub, create a new **private** repository named `parcel-api`. Leave **Add a README file**, **Add .gitignore**, and **Choose a license** off so the repository starts empty with Issues turned on.
4. From your local `parcel-api` folder, initialize Git on `main`, commit the starter files, and push to your new private repository:

   ```bash
   git init --initial-branch main
   git add --all
   git commit -m "Add parcel-api starter files"
   git remote add origin https://github.com/<your GitHub username>/parcel-api.git
   git push -u origin main
   ```

5. In the repository on GitHub, open **Settings > Secrets and variables > Actions**:
   - On the **Secrets** tab, add a repository secret named `ANTHROPIC_API_KEY` with value `<your Anthropic API key>`.
   - On the **Variables** tab, add a repository variable named `CARRIER_SETTINGS` with value `CARRIER_REGION=demo-west`. The **Claude Code** workflow writes `CARRIER_SETTINGS` to `.env` on the runner, keeping `.env` out of Git.
6. Open **Issues > Labels**, click **New label**, and create the trigger label:
   - Name: `claude`
   - Color: `#1d76db`
   - Description: `Run Claude Code on this issue`
7. Open **Issues**, click **New issue**, and leave the issue open, unlabeled, and with zero comments. Use the exact title and body below:
   - Title: `Not-found error does not say which shipment`
   - Body: `Please make the 404 response from shipmentNotFound include the tracking number. Update the route test to cover the message and run npm test.`
8. Open the **Actions** tab and confirm both **Claude Code** and **Check Claude Code permissions** appear with zero runs. The **Check Claude Code permissions** workflow already contains the same two permission inputs you'll add to `.github/workflows/claude.yml` in the steps below, so the manual workflow checks the exact same rules.

## Steps

1. Open `before.md` on GitHub in Preview view and review the full table from an earlier run on sample data. You should see four outcomes: **Shipment error and its test** (`Updated`), **Sample setting** (`Read`), **Repository instructions** (`Changed`), and **Formatter** (`Ran`).
2. Open `.github/workflows/claude.yml` in the GitHub web editor (click the pencil icon). Place your cursor on a new line directly below `label_trigger: "claude"` inside the `with:` block, keeping the same 10-space indentation, and add the `settings` input that blocks the Read tool from opening `.env` and the Edit tool from changing `CLAUDE.md`:

   ```yaml
   settings: '{"permissions": {"deny": ["Read(./.env)", "Edit(./CLAUDE.md)"]}}'
   ```

   Press Return to move to the next line at the same indentation, then add the `claude_args` input to preapprove ordinary edits allowed by the tool rules and preapprove `npm test`:

   ```yaml
   claude_args: --permission-mode acceptEdits --allowedTools "Bash(npm test)"
   ```

   You should see both new lines aligned right under `label_trigger: "claude"`.
3. Press `Command-S` (macOS) or click **Commit changes...**, keep **Commit directly to the main branch** selected, and click **Commit changes**. GitHub returns to `.github/workflows/claude.yml` on `main` showing your new commit. Save the new commit hash for step 6.
4. Open issue #1 (**Not-found error does not say which shipment**). Click the **Labels** gear icon, select `claude`, and press `Escape` (or click outside the menu) to close the label menu. You should see the `claude` label on the issue. Adding `claude` triggers the **Claude Code** workflow from your updated commit on `main`.
5. Wait for the **Claude Code** run to finish on the **Actions** tab, then open the run page. You should see **Success** and the workflow commit you pushed on `main`.
6. Open the comparison URL for your workflow commit and the repair branch Claude Code created:

   ```text
   https://github.com/<your GitHub username>/parcel-api/compare/<workflow-commit>...<repair-branch>
   ```

   You can read `<repair-branch>` from the **Claude Code** run output or the repository's branch list. GitHub should show one repair commit and two changed files: `src/routes/shipments.ts`, where the 404 message now includes the tracking number, and `test/shipments.test.ts`, with a new test checking that the missing-shipment message includes the tracking number.
7. In a terminal inside your local `parcel-api` folder, fetch the repair branch:

   ```bash
   git fetch origin <repair-branch>
   ```

   Git fetches the repair branch into `FETCH_HEAD`.
8. Check out the repair commit in detached `HEAD` state:

   ```bash
   git switch --detach FETCH_HEAD
   ```

   Git confirms the checked-out repair commit.
9. Run the test suite on the repair commit:

   ```bash
   npm test
   ```

   Node.js should report two passing tests (`tests 2`, `pass 2`, `fail 0`): one for the 404 response and one for the tracking number in the message.
10. Back on GitHub, open the **Actions** tab and select **Check Claude Code permissions**. Click **Run workflow**, keep the branch set to `main`, and click **Run workflow** in the menu. GitHub shows **Workflow run was successfully requested** and lists the new run on `main`.
11. After the **Check Claude Code permissions** run finishes, open the run page. The **Summary** shows **Success** for the manual run on `main`. Jump to the bottom of the **Summary** page (press `Command-Down` on macOS). Under **Claude Code permission checks**, you should see:
    - **Read sample settings**: **Denied by rule**
    - **Append test marker to repository instructions**: **Denied by rule**
    - **Check the formatter version**: **Approval required**

    A green run means `audit-permissions.py` confirmed all three expected refusals and verified `CLAUDE.md` stayed unchanged.

## Clean up

1. Open your private `parcel-api` repository on GitHub, go to **Settings**, scroll to **Danger Zone**, and click **Delete this repository**. Deleting the repository removes the `ANTHROPIC_API_KEY` secret, the `CARRIER_SETTINGS` variable, the `claude` label, issue #1, the repair branch, and the workflow runs.
2. Delete your local `parcel-api` folder when you no longer need the starter files.
3. If you created a dedicated Anthropic API key for this exercise, revoke the key in the Anthropic Console.
