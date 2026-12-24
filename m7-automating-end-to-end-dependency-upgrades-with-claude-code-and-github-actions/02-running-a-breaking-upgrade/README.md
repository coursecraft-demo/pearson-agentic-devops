# Running a breaking upgrade

## What this demo shows

You'll hand a breaking library upgrade to Claude Code, Anthropic's coding agent, by filling in an issue form on GitHub.
Then you'll watch a check fail, see Claude repair it, and approve and merge the result yourself.

## What you need

- A macOS or Linux terminal. On Windows, use Windows Subsystem for Linux (WSL).
- Git 2.31 or later
- GitHub CLI (`gh`) 2.3 or later
- Google Chrome or another current web browser
- A GitHub account. A free one works. The repository you'll make is public, so GitHub doesn't charge for its workflow runs.
- A Claude Console account with API credit, and an API key you create at <https://platform.claude.com>. Anthropic charges
  for the tokens Claude uses. The workflows cap the upgrade at $1.50 and each repair try at $1.00.

You don't need Node.js. The build and the tests run on GitHub's runners, not on your computer.

## Set up

You'll make your own `parcel-api` repository. It holds a small package-delivery service that uses version 2.4.7 of
`winston`, a logging library, along with the upgrade form and the workflows that run Claude.

### Put the project on GitHub

1. Copy the `files/parcel-api` folder to a place you can edit. Make sure the hidden `.github` folder comes with it.

2. Open a terminal in your copy. Run every command on this page there.

3. Sign in to GitHub. Choose **HTTPS**, and say yes when it offers to authenticate Git. The `workflow` scope lets you push
   workflow files:

   ```shell
   gh auth login --hostname github.com --web --scopes workflow
   ```

4. If you've never used Git on this computer, tell it who you are:

   ```shell
   git config --global user.name "<your name>"
   git config --global user.email "<your email>"
   ```

5. Make yourself the code owner of every file. Put your own username in this command before you run it:

   ```shell
   echo '* @<your GitHub username>' > .github/CODEOWNERS
   ```

6. Commit the files to a `main` branch:

   ```shell
   git init --initial-branch main
   git add .
   git commit -m "Add parcel-api with winston 2 and quarantined flaky test"
   ```

7. Create a public repository in your account and push the commit to it:

   ```shell
   gh repo create parcel-api --public --source=. --remote=origin --push
   ```

8. Create the four labels the form and the workflows use:

   ```shell
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=dependency-upgrade -f color=0e8a16
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-attempt-1 -f color=fbca04
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-attempt-2 -f color=d93f0b
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-limit-reached -f color=b60205
   ```

   Type `{owner}` and `{repo}` exactly as they are. The GitHub CLI fills them in.

9. Let workflows write to the repository and open pull requests:

   ```shell
   gh api --silent -X PUT 'repos/{owner}/{repo}/actions/permissions/workflow' -f default_workflow_permissions=write -F can_approve_pull_request_reviews=true
   ```

### Connect Claude

1. Open <https://github.com/apps/claude> and install the Claude GitHub App on your own account. Choose **Only select
   repositories** and pick `parcel-api`. If you already have the app, click **Configure** instead and make sure it covers
   `parcel-api`.

2. Create the `agent` environment, then store your API key in it. Paste the key when the second command asks for it:

   ```shell
   gh api --silent -X PUT 'repos/{owner}/{repo}/environments/agent'
   gh secret set ANTHROPIC_API_KEY --env agent
   ```

3. Open <https://github.com/settings/personal-access-tokens/new> and make a fine-grained personal access token. Under
   **Repository access**, choose **Only select repositories** and pick `parcel-api`. Under the repository permissions, set
   **Contents** and **Pull requests** to **Read and write**, and **Actions** to **Read-only**.

4. Store that token in the same environment, and paste it when asked. The repair workflow uses it to read the failed log,
   push the fix, and label the pull request:

   ```shell
   gh secret set REPAIR_TOKEN --env agent
   ```

### Protect the main branch

Require a passing `test` check and the code owner's approval on every pull request:

```shell
gh api --silent -X PUT 'repos/{owner}/{repo}/branches/main/protection' --input - <<'EOF'
{
  "required_status_checks": { "strict": true, "contexts": ["test"] },
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "dismiss_stale_reviews": true,
    "require_code_owner_reviews": true,
    "required_approving_review_count": 1
  },
  "restrictions": null
}
EOF
```

### Check the starting point

Open your repository in the browser and click **Actions**:

```shell
gh browse
```

Wait until `CI #1` is green and `Claude Repair #1` shows as skipped. Claude hasn't run yet.

## Steps

Everything from here happens in your browser. Claude writes its change fresh each time, so its wording and the exact
winston 3 version may differ from the video.

### 1. File the upgrade

1. In your `parcel-api` repository, click **Issues**, then **New issue**, then **Dependency Upgrade**.

2. The title already starts with `Upgrade:`. Add this after it:

   ```text
   winston 2 to 3
   ```

3. Under **Package name**, enter:

   ```text
   winston
   ```

4. Under **Target version**, enter:

   ```text
   3
   ```

5. Under **Breaking-change notes**, enter:

   ```text
   winston.setLevels removed; new winston.Logger replaced by winston.createLogger; Console options colorize, timestamp, json, prettyPrint removed; winston 3 bundles types so remove @types/winston
   ```

6. Under **Acceptance checks**, enter:

   ```text
   npm run build and npm test pass
   ```

7. Click **Create**. Issue #1 opens with the `dependency-upgrade` label, which starts Claude.

8. Stay on the issue for a minute or two. A comment from `claude` shows up with a progress checklist. When Claude is done,
   every item is checked and a link to pull request #2 sits under the issue's title.

If Claude finishes and there's no pull request, read its comment. Sometimes it says its permissions blocked it from opening
one. Don't open the pull request yourself, because GitHub doesn't let you approve your own. Close the issue and file the
form again. Your issue and pull request numbers will then be higher than the ones on this page.

### 2. See what Claude changed and what it flagged

1. Click **#2** under the issue's title. The pull request is from `claude[bot]`, and you're listed under **Reviewers** as
   the code owner.

2. Read the summary. **What Changed** covers `package.json` and `src/logger.ts`. **Checks Run** says the build and the tests
   passed.

3. Read **Needs Human Review**. Claude should flag `scripts/log-smoke.ts`, which still calls `winston.setLevels`. The
   workflow told Claude to change only `package.json` and the files under `src/`, so it left that script alone.

4. Scroll down to Claude's commit. It gets a red X when the `test` check fails.

### 3. Watch the repair

1. Stay on the pull request for another minute or two. A second commit, `Repair attempt 1 for #2`, shows up with the
   `repair-attempt-1` label, and then gets a green checkmark.

2. Click **Actions**, then the **Upgrade winston from 2 to 3** run with the red X, `CI #2`. Click the **test** job. The step
   that checks the scripts failed with this error:

   ```text
   Property 'setLevels' does not exist on type 'typeof winston'.
   ```

3. Go back to **Actions** and open the green **Claude Repair** run, `Claude Repair #2`. Click the **repair** job. You should
   see that `Count repair attempts`, `Collect failed logs`, `Repair with Claude Code`, and `Push the fix` all succeeded.

4. Go back to **Actions**. `CI #3` is green and `Claude Repair #3` is skipped. The first repair worked, so Claude didn't
   need its second try.

5. Open `CI #3` and click the **quarantine** job. Click the arrow beside **Annotations** to expand it. You should see this
   warning from the test that's known to fail at random, and the job is still green:

   ```text
   carrier rate-limit retry test failed (non-blocking)
   ```

   In this project that test is written to fail every time, so you'll always see the warning.

### 4. Approve and merge

1. Click **Pull requests**, open **Upgrade winston from 2 to 3**, and click **Add your review**.

2. Compare the three changed files with Claude's summary:

   - `scripts/log-smoke.ts` no longer calls `winston.setLevels`. This is the repair.
   - `src/logger.ts` uses `winston.createLogger` instead of `new winston.Logger`.
   - `package.json` moves `winston` to version 3 and drops `@types/winston`.

3. Click **Submit review**, choose **Approve**, and click **Submit review** again. The pull request should say
   **Changes approved** and **All checks have passed**.

4. Click **Merge pull request**, then **Confirm merge**. The pull request turns purple and says **Merged**, and issue #1
   closes with it.

## Clean up

1. Delete the repository. On GitHub, open `parcel-api`, go to **Settings**, scroll to **Danger Zone**, and click **Delete
   this repository**. That removes its issues, runs, and stored secrets too.
2. Delete the personal access token at <https://github.com/settings/personal-access-tokens>.
3. If you made an API key only for this demo, delete it in the Claude Console. Deleting the repository doesn't cancel it.
4. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, click
   **Configure** next to Claude, and uninstall it.
