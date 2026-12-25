# Swapping checks and caps

## What this demo shows

You'll copy two Claude Code workflows from one repository into another, then change them to fit the second one. Afterward,
repairs start when that repository's own checks fail, and an upgrade has time for its slower tests.

## What you need

- A macOS or Linux terminal. On Windows, use Windows Subsystem for Linux (WSL).
- Git 2.31 or later
- GitHub CLI (`gh`) 2.6 or later
- Google Chrome or another current web browser
- A GitHub account. A free one works. The repository you'll make is public, so GitHub doesn't charge for its workflow runs.
- A Claude Console account with API credit, and an API key you create at <https://platform.claude.com>. Anthropic charges
  for the tokens Claude Code uses. Claude Code gets up to two tries at repairing the pull request in this demo, and the
  workflow stops each try at $1.00.

You don't need Node.js. The checks run on GitHub's runners, not on your computer.

## Set up

You'll work with two projects. `parcel-api` is a package-delivery service that already has the two workflows, and you only
copy files out of it, so it stays on your computer. `dispatch-worker` is a job-processing service that needs them, and you'll
put it on GitHub.

### Put dispatch-worker on GitHub

1. Copy the three folders in `files/` to the same place, side by side, somewhere you can edit them: `parcel-api`,
   `dispatch-worker`, and `dispatch-worker-job-priority`. Make sure the hidden `.github` folders come along.

2. Open a terminal in your copy of `dispatch-worker`. Run every command on this page there.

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

5. Commit the files to a `main` branch:

   ```shell
   git init --initial-branch main
   git add .
   git commit -m "Add dispatch-worker service and Checks workflow"
   ```

6. Create a public repository in your account and push the commit to it:

   ```shell
   gh repo create dispatch-worker --public --source=. --remote=origin --push
   ```

   The push starts the repository's checks, which take about six minutes. You can keep going while they run.

7. Create the four labels the workflows use:

   ```shell
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=dependency-upgrade -f color=0e8a16
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-attempt-1 -f color=fbca04
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-attempt-2 -f color=d93f0b
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-limit-reached -f color=b60205
   ```

   Type `{owner}` and `{repo}` exactly as they are. The GitHub CLI fills them in.

### Add the teammate's branch

The `dispatch-worker-job-priority` folder holds the project as a teammate changed it. Only `src/worker.ts` is different, and
it has a type error on purpose. Push it as a branch, then go back to `main`:

```shell
git switch --create job-priority
cp ../dispatch-worker-job-priority/src/worker.ts src/worker.ts
git commit -am "Add a priority to queued jobs"
git push --set-upstream origin job-priority
git switch main
```

### Connect Claude Code

1. Open <https://github.com/apps/claude> and install the Claude GitHub App on your own account. Choose **Only select
   repositories** and pick `dispatch-worker`. If you already have the app, click **Configure** instead and make sure it
   covers `dispatch-worker`.

2. Create the `agent` environment, then store your API key in it. Paste the key when the second command asks for it:

   ```shell
   gh api --silent -X PUT 'repos/{owner}/{repo}/environments/agent'
   gh secret set ANTHROPIC_API_KEY --env agent
   ```

3. Open <https://github.com/settings/personal-access-tokens/new> and make a fine-grained personal access token. Under
   **Repository access**, choose **Only select repositories** and pick `dispatch-worker`. Under the repository
   permissions, set **Actions** to **Read-only**, and set **Contents**, **Issues** and **Pull requests** to **Read and
   write**.

4. Store that token as a second secret, and paste it when asked. The repair workflow uses it to read the failed log, push a
   fix, and label the pull request:

   ```shell
   gh secret set REPAIR_TOKEN
   ```

## Steps

### 1. Copy the workflows

1. Copy the upgrade request form and both workflows from `parcel-api`:

   ```shell
   cp -R ../parcel-api/.github/ISSUE_TEMPLATE .github/ && cp ../parcel-api/.github/workflows/{dependency-upgrade,claude-repair}.yml .github/workflows/
   ```

2. List what's there now:

   ```shell
   find .github -type f | sort
   ```

   You should see the three copied files, plus `.github/workflows/checks.yml`, which was already there.

3. Push the copies to `main`:

   ```shell
   git add .github
   git commit -m "Copy the upgrade and repair workflows from parcel-api"
   git push
   ```

### 2. See that no repair starts

1. Open the teammate's pull request:

   ```shell
   gh pr create -B main -H job-priority -t "Add a priority to queued jobs" -b "Queued jobs can carry a priority."
   ```

   You should see the pull request's address.

2. Give its checks a minute to start, then wait for them to finish. They take about six minutes:

   ```shell
   gh pr checks job-priority --watch
   ```

   `lint` and `unit` pass, and `typecheck` fails.

3. Open the pull request in your browser. Its commit has a red X:

   ```shell
   gh pr view job-priority --web
   ```

4. Click **Actions**. The **Add a priority to queued jobs** run failed. **Claude Repair** is in the list of workflows on the
   left, but it has no runs.

### 3. Fix the name

1. Compare the name of each repository's checks with the name the repair workflow waits for:

   ```shell
   grep -E '^name:|workflows:' ../parcel-api/.github/workflows/ci.yml .github/workflows/{checks,claude-repair}.yml
   ```

   `parcel-api` calls its checks `CI`, and `dispatch-worker` calls them `Checks`. The copied repair workflow still waits for
   `["CI"]`.

2. Make it wait for `Checks`. On Linux or WSL, leave out the `''` after `-i`, here and in the later `sed` commands:

   ```shell
   sed -i '' 's/"CI"/"Checks"/' .github/workflows/claude-repair.yml && git diff
   ```

   One line changes, from `workflows: ["CI"]` to `workflows: ["Checks"]`.

### 4. Raise the time limit

1. In your browser, click the failed **Add a priority to queued jobs** run and look at the job times. The whole run took
   about five and a half minutes, and nearly all of that was `unit`. If Claude Code runs those tests twice during an upgrade,
   that's about 11 minutes.

2. Check the limits in the copied upgrade workflow:

   ```shell
   grep -n -E 'timeout-minutes|max-turns|max-budget' .github/workflows/dependency-upgrade.yml
   ```

   You should see `timeout-minutes: 15`, `--max-turns 40`, and `--max-budget-usd 1.50`. Two test runs would use 11 of those 15
   minutes.

3. Raise the time limit to 30 minutes and leave the other two alone:

   ```shell
   sed -i '' 's/timeout-minutes: 15/timeout-minutes: 30/' .github/workflows/dependency-upgrade.yml && grep -n -E 'timeout-minutes|max-turns|max-budget' .github/workflows/dependency-upgrade.yml
   ```

   Only the first line changes. It now says `timeout-minutes: 30`.

### 5. Remove the file limit

1. List the package files and read the start of Claude Code's prompt:

   ```shell
   ls package*.json && grep -A 3 'prompt:' .github/workflows/dependency-upgrade.yml
   ```

   `dispatch-worker` has a `package-lock.json`, and its checks fail when that file is out of date. The prompt says
   `Modify only package.json and files under src/`, so Claude Code couldn't update it.

2. Take that limit out of the prompt:

   ```shell
   sed -i '' 's/Modify only.*request, then run/Run/' .github/workflows/dependency-upgrade.yml && grep -A 3 'prompt:' .github/workflows/dependency-upgrade.yml
   ```

   That line of the prompt now says `Run only the acceptance checks listed in the issue.`

### 6. Run the check again

1. Push all three changes to `main`. GitHub uses the copy of the repair workflow on `main`, so the fix does nothing until
   it's there:

   ```shell
   git commit -am "Fit the copied workflows to dispatch-worker"
   git push
   ```

2. In your browser, go back to the failed run. Click **Re-run jobs**, then **Re-run failed jobs**. Only `typecheck` is
   listed. Click **Re-run jobs**.

3. Wait about 20 seconds for the run to fail again, then click **Actions**. This time a **Claude Repair** run is at the top
   of the list.

4. Give the repair a minute or two, then open the pull request again. If Claude Code's fix worked, there's a new commit named
   `Repair attempt 1 for #1`, and the checks are running on it.

You may also see **Claude Repair** runs marked as skipped. They start whenever `Checks` finishes, and they do nothing unless
a pull request's checks failed.

## Clean up

1. Delete the repository. On GitHub, open `dispatch-worker`, go to **Settings**, scroll to **Danger Zone**, and click
   **Delete this repository**. That removes its pull requests, runs, and stored secrets too.
2. Delete the personal access token at <https://github.com/settings/personal-access-tokens>.
3. If you made an API key only for this demo, delete it in the Claude Console. Deleting the repository doesn't cancel it.
4. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, click
   **Configure** next to Claude, and uninstall it.
