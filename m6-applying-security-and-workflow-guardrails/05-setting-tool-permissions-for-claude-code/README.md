# Setting tool permissions for Claude Code

## What this demo shows

You'll limit what Claude Code can read, edit, and run in a GitHub Actions workflow, then have Claude Code repair an error message under those limits. You'll also run a separate workflow to see what happens when Claude Code tries three calls you haven't approved.

## What you need

- Git 2.31 or later, Node.js 22.0 or later, and npm 10.0 or later.
- PowerShell 7.0 or later. The commands also work in Bash or Zsh.
- A current version of Visual Studio Code, or another text editor.
- A GitHub account with GitHub Actions. Runs in a private repository use your plan's included minutes, and GitHub can charge you for minutes beyond those. See [GitHub Actions billing](https://docs.github.com/en/actions/concepts/billing-and-usage).
- A Claude Console account with an Anthropic API key and API credits. Anthropic charges for the tokens Claude Code uses in both workflows. See [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing).

## Set up

1. Copy the `files/parcel-api` folder to a place you can edit, including the hidden `.github` folder and `.gitignore` file. Open a terminal in your copy and run the starter test:

   ```powershell
   npm test
   ```

   You should see one passing test.

2. On GitHub, create an empty private repository named `parcel-api`, with no README, license, or `.gitignore`. Git needs to be [signed in to GitHub over HTTPS](https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git). If you sign in with a classic personal access token, give the token the `repo` and `workflow` scopes, because you'll push workflow files.

3. In your copy of `parcel-api`, commit the files and push them to your repository:

   ```powershell
   git init --initial-branch main
   ```

   ```powershell
   git add --all
   ```

   ```powershell
   git commit -m "Add parcel-api starter files"
   ```

   ```powershell
   git remote add origin https://github.com/<your GitHub username>/parcel-api.git
   ```

   ```powershell
   git push -u origin main
   ```

4. In the repository's **Settings > Secrets and variables > Actions**, add a repository secret named `ANTHROPIC_API_KEY` with the value `<your Anthropic API key>`. On the **Variables** tab, add a repository variable named `CARRIER_SETTINGS` with the value `CARRIER_REGION=demo-west`. The repair workflow writes this sample setting to `.env` on the runner.

5. In **Issues > Labels**, create a label named `claude`.

6. Create an issue with the title and body below. Leave the issue unlabeled, because adding the label starts Claude Code.

   ```text
   Not-found error does not say which shipment
   ```

   ```text
   Please make the 404 response from shipmentNotFound include the tracking number. Update the route test to cover the message and run npm test.
   ```

7. Open the **Actions** tab. You should see the **Claude Code** and **Check Claude Code permissions** workflows, with no runs.

## Steps

1. Open `before.md` on GitHub. This summary of an earlier run on sample data shows that Claude Code fixed the shipment error, but also read a sample setting, changed the repository's instructions, and ran a formatter.

2. Open `.github/workflows/claude.yml` in your editor. On a new line under `label_trigger: "claude"`, add the `settings` input. Keep the ten spaces at the start, so the input lines up with `label_trigger`:

   ```yaml
             settings: '{"permissions": {"deny": ["Read(./.env)", "Edit(./CLAUDE.md)"]}}'
   ```

   The two rules block Claude Code's Read tool on `.env` and its Edit tool on `CLAUDE.md`.

3. On the next line, add the `claude_args` input with the same ten spaces, then save the file:

   ```yaml
             claude_args: --permission-mode acceptEdits --allowedTools "Bash(npm test)"
   ```

   The `acceptEdits` mode preapproves ordinary file edits that your deny rules don't block. The `--allowedTools` option preapproves `npm test`.

4. Commit and push the workflow:

   ```powershell
   git commit -am 'Set tool rules' && git push origin main
   ```

   Git prints the new commit and the push from `main` to `main`. Keep the short commit ID for step 6.

5. Open your issue on GitHub and add the `claude` label. In **Actions**, open the new **Claude Code** run. When the run finishes, you should see **Success** and the commit you just pushed.

6. Find the repair branch in the repository's branch list. Its name starts with `claude/`. Put your username, your commit ID, and the branch name in this address, then open the address in your browser:

   ```text
   https://github.com/<your GitHub username>/parcel-api/compare/<workflow commit>...<repair branch>
   ```

   You should see one commit with two changed files: `src/routes/shipments.ts`, where the 404 message now includes the tracking number, and `test/shipments.test.ts`, where a new test checks for the number. Claude Code writes a new repair each time, so your wording may differ from the video.

7. Back in your terminal, fetch the repair branch:

   ```powershell
   git fetch origin <repair branch>
   ```

   Git prints the branch name and `FETCH_HEAD`.

8. Check out the repair commit:

   ```powershell
   git switch --detach FETCH_HEAD
   ```

   Git prints `HEAD is now at` and the commit.

9. Run the tests on the repair:

   ```powershell
   npm test
   ```

   You should see two passing tests, one for the 404 response and one for the tracking number.

10. The issue never asked for a blocked call, so a good repair doesn't show that your rules block anything. In **Actions**, open **Check Claude Code permissions**, select **Run workflow**, keep the `main` branch, and select **Run workflow** again. This workflow has the same two inputs and asks Claude Code to try three calls.

11. Open the run when it finishes and scroll to the **Claude Code permission checks** section of its summary. You should see these results:

    - Read sample settings: **Denied by rule**. Your deny rule blocked the Read call on `.env`.
    - Append test marker to repository instructions: **Refused**. Claude Code refused this Bash command without naming a rule, and `CLAUDE.md` stayed unchanged.
    - Check the formatter version: **Approval required**. Nobody can approve a command during the run, so the command didn't run.

    The results cover these three calls only. If the last job step fails with `Expected exactly one refused attempt` or `Unexpected tool call count`, Claude Code tried a different set of calls, so run the workflow again.

## Clean up

1. In the GitHub repository's **Settings > General > Danger Zone**, delete the repository. GitHub also removes the repository's secret, variable, issue, branches, and runs.
2. If you made an Anthropic API key for this demo, delete the key in the Claude Console.
