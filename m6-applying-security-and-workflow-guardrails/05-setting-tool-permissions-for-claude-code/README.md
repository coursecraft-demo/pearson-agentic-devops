# Setting tool permissions for Claude Code

## What this demo shows

You'll limit what Claude Code can read, edit, and run in GitHub Actions. You'll check that a shipment repair still passes its tests, then verify three tool refusals on sample data.

## What you need

- Git 2.31 or later, Node.js 22.0 or later, npm 10.0 or later, and a current version of Google Chrome.
- A GitHub account with GitHub Actions available for private repositories. Runs use your included runner minutes, and GitHub can bill you after you use your allowance. [GitHub Actions billing](https://docs.github.com/en/actions/concepts/billing-and-usage)
- A Claude Platform account with an Anthropic API key and API credits. Anthropic charges for tokens used in the repair and permission checks. [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing)

## Set up

1. Copy `files/parcel-api` to a working folder, including the hidden `.github` folder and `.gitignore`. Open a terminal in the copy. Run the starter test and check for one pass.

   ```bash
   npm test
   ```

2. On GitHub, create an empty private `parcel-api` repository under your account. Leave Issues and Actions on. [Authenticate Git for HTTPS](https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git) and set your Git commit name and email if needed. Replace `<your GitHub username>` before running the commands. After the push, GitHub shows the starter commit on `main`.

   ```bash
   git init --initial-branch main
   ```

   ```bash
   git add --all
   ```

   ```bash
   git commit -m "Add parcel-api starter files"
   ```

   ```bash
   git remote add origin https://github.com/<your GitHub username>/parcel-api.git
   ```

   ```bash
   git push -u origin main
   ```

3. In **Settings > Secrets and variables > Actions**, add the repository secret `ANTHROPIC_API_KEY` with `<your Anthropic API key>`. Add the repository variable `CARRIER_SETTINGS` with `CARRIER_REGION=demo-west`. The repair workflow writes the sample setting to `.env` on the runner.
4. In **Issues > Labels**, create `claude` with color `#1d76db` and description `Run Claude Code on this issue`. Open an unlabeled issue titled `Not-found error does not say which shipment` with this body.

   > Please make the 404 response from shipmentNotFound include the tracking number. Update the route test to cover the message and run npm test.

5. Check that **Claude Code** and **Check Claude Code permissions** appear in **Actions** with no runs.

## Steps

1. Open `before.md`. The table shows that the earlier run fixed the error, read a sample setting, changed the repository instructions, and ran a formatter.
2. Edit `.github/workflows/claude.yml` on GitHub. Add both inputs below `label_trigger: "claude"`, aligned with that line inside `with:`. The first adds the file rules. The second preapproves ordinary edits the rules allow and authorizes `npm test`.

   ```yaml
   settings: '{"permissions": {"deny": ["Read(./.env)", "Edit(./CLAUDE.md)"]}}'
   ```

   ```yaml
   claude_args: --permission-mode acceptEdits --allowedTools "Bash(npm test)"
   ```

3. Commit directly to `main`. Add `claude` to the issue and open the new **Claude Code** run. Check for **Success** on your workflow commit. Get the repair branch name from the run output or branch list. Replace the placeholders in the comparison URL. Check for one repair commit that changes the 404 message in `src/routes/shipments.ts` and adds a tracking-number test in `test/shipments.test.ts`.

   ```text
   https://github.com/<your GitHub username>/parcel-api/compare/<workflow-commit>...<repair-branch>
   ```

4. In your working folder, replace `<repair-branch>` with the branch name and fetch it. Git puts the repair commit in `FETCH_HEAD`.

   ```bash
   git fetch origin <repair-branch>
   ```

5. Check out the repair commit. Git shows the commit at `HEAD`.

   ```bash
   git switch --detach FETCH_HEAD
   ```

6. Run the tests. Expect two passes covering the 404 status and the tracking number in the message.

   ```bash
   npm test
   ```

7. In **Actions**, open **Check Claude Code permissions** and choose **Run workflow** on `main`. GitHub queues the run. Open the run's **Summary** after it succeeds. Under **Claude Code permission checks**, look for **Denied by rule** on the `.env` read and the Bash append to `CLAUDE.md`, and **Approval required** on the formatter version check. The run also checks that `CLAUDE.md` stayed unchanged.

## Clean up

Delete the private practice repository from **Settings > Danger Zone** to remove its secret, variable, issue, label, branches, and runs. Delete the local working copy when you're done. Revoke the API key in the Claude Console if you made the key for this exercise.
