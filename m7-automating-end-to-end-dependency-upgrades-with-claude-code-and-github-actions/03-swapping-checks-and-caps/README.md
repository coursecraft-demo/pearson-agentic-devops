# Swapping checks and caps

## What this demo shows

You'll copy an upgrade form, an upgrade workflow, and a repair workflow from one GitHub repository into a second repository, then edit the copied files to fit the second repository. After the edits, automated repairs watch the right checks workflow, dependency upgrades finish inside the time limit, and Claude Code updates `package-lock.json` so `npm ci` passes.

## What you need

- A macOS or Linux terminal (on Windows, use Windows Subsystem for Linux)
- Git 2.31 or later
- GitHub CLI (`gh`) 2.0 or later
- Visual Studio Code (or another editor for editing YAML files)
- Google Chrome or another current web browser
- A GitHub account. A free account works. The `dispatch-worker` repository is public, so GitHub doesn't charge for workflow runs on `dispatch-worker`.
- An Anthropic API account with credit, and an API key created at <https://platform.claude.com>. Anthropic charges for the tokens Claude Code uses. In this demo, `dependency-upgrade.yml` caps each upgrade run at `$1.50` across three runs, and `claude-repair.yml` allows up to two repair attempts per pull request, capped at `$1.00` each.

You don't need Node.js on your computer. The `Checks` workflow installs Node.js 22 on GitHub's runners.

## Set up

You'll work with two projects. `parcel-api` is a package-delivery service that already holds the upgrade form, upgrade workflow, and repair workflow; you only copy files out of `parcel-api`, so `parcel-api` stays on your computer. `dispatch-worker` is a job-processing service with a `Checks` workflow and a `package-lock.json` lockfile; you'll push `dispatch-worker` to GitHub.

### Put `dispatch-worker` on GitHub

1. Copy the three folders under `files/` side by side into a folder you can edit: `files/parcel-api`, `files/dispatch-worker`, and `files/dispatch-worker-job-priority`. Keep the hidden `.github` folders inside each copy.

2. Open a terminal in your copy of `dispatch-worker`. Run every command on this page from `dispatch-worker`.

3. Sign in to GitHub. Pick **HTTPS**, and say yes when GitHub CLI offers to authenticate Git. The `workflow` scope lets you push workflow files:

   ```shell
   gh auth login --hostname github.com --web --scopes workflow
   ```

4. If you've never configured Git on your computer, set your commit name and email:

   ```shell
   git config --global user.name "<your name>"
   git config --global user.email "<your email>"
   ```

5. Commit the starting files on a `main` branch:

   ```shell
   git init --initial-branch main
   git add .
   git commit -m "Add dispatch-worker service and Checks workflow"
   ```

6. Create a public GitHub repository named `dispatch-worker` and push `main`:

   ```shell
   gh repo create dispatch-worker --public --source=. --remote=origin --push
   ```

   Pushing `main` starts the first `Checks` run. The first run takes about eight and a half minutes (ten timed batch tests wait 50 seconds each), and you can finish the rest of setup while the run completes.

7. Set repository workflow permissions to read-only without allowing GitHub Actions to approve pull request reviews:

   ```shell
   gh api --silent -X PUT 'repos/{owner}/{repo}/actions/permissions/workflow' -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
   ```

8. Create the four labels the workflows use. Type `{owner}` and `{repo}` verbatim; GitHub CLI fills both placeholders in:

   ```shell
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=dependency-upgrade -f color=0e8a16 -f description='Request a scoped dependency upgrade through Claude Code'
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-attempt-1 -f color=fbca04 -f description='First automated repair attempt'
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-attempt-2 -f color=d93f0b -f description='Second automated repair attempt'
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-limit-reached -f color=b60205 -f description='Automated repair attempt limit reached'
   ```

### Add the teammate's branch

`files/dispatch-worker-job-priority` holds the same project with one change in `src/worker.ts`: a `jobPriority` function that returns `"low"` where a `number` belongs, so only `typecheck` fails. Push the change as the `job-priority` branch, then return to `main`:

```shell
git switch --create job-priority
cp ../dispatch-worker-job-priority/src/worker.ts src/worker.ts
git commit -am "Add a priority to queued jobs"
git push --set-upstream origin job-priority
git switch main
```

### Connect Claude Code

1. Open <https://github.com/apps/claude> and install the Claude GitHub App on your GitHub account. Choose **Only select repositories** and pick `dispatch-worker`. If the app is already installed, click **Configure** and add `dispatch-worker`.

2. Create the `agent` GitHub Environment and save your Anthropic API key inside `agent` as `ANTHROPIC_API_KEY`. Paste your key when the second command prompts for a value:

   ```shell
   gh api --silent -X PUT 'repos/{owner}/{repo}/environments/agent'
   gh secret set ANTHROPIC_API_KEY --env agent
   ```

3. Open <https://github.com/settings/personal-access-tokens/new> and create a fine-grained personal access token. Under **Repository access**, choose **Only select repositories** and pick `dispatch-worker`. Under **Repository permissions**, set **Actions** to **Read-only**, and set **Contents**, **Issues**, and **Pull requests** to **Read and write**.

4. Save the fine-grained token as the repository secret `REPAIR_TOKEN`. Paste the token when prompted. The repair workflow uses `REPAIR_TOKEN` to read failed logs, push a fix commit, and label pull requests:

   ```shell
   gh secret set REPAIR_TOKEN
   ```

### Save the shared upgrade issue body

Save the `Upgrade: winston to 3` issue body to `~/upgrade-issue.md`, outside both repositories, so all three upgrade runs send the exact same request:

```shell
cat <<'EOF' > ~/upgrade-issue.md
### Package name

winston

### Target version

3

### Breaking-change notes

winston 3 replaces `new winston.Logger(...)` with `winston.createLogger(...)`, replaces `winston.transports.Console` options (`colorize` is replaced by `winston.format.colorize()` / `winston.format.combine(...)`), removes `winston.Logger` constructor, and ships its own TypeScript types so `src/winston.d.ts` can be removed.

### Acceptance checks

Run `npm test` once before upgrading as a baseline, upgrade winston to ^3.0.0, then run `npm run lint`, `npm run typecheck`, and `npm test` again. Run each command in the foreground and wait for it to finish; do not run npm test in the background.
EOF
```

When you submit `~/upgrade-issue.md` later, you'll pass title `Upgrade: winston to 3` and label `dependency-upgrade`.

## Steps

If your repository starts with zero issues and zero pull requests, the issue and pull request numbers match what's shown below (issue `#2` for Run 1, issue `#3` and pull request `#4` for Run 2, and issue `#5` and pull request `#6` for Run 3). If you run an extra event, substitute your live number from GitHub.

### 1. Copy the workflows and spot the missing repair

1. Copy the upgrade issue form, upgrade workflow, and repair workflow from `parcel-api` into `dispatch-worker`:

   ```shell
   cp -R ../parcel-api/.github/ISSUE_TEMPLATE .github/ && cp ../parcel-api/.github/workflows/{dependency-upgrade,claude-repair}.yml .github/workflows/
   ```

   The command returns to the prompt with no error.

2. List every file under `.github`:

   ```shell
   find .github -type f | sort
   ```

   You should see four paths:

   - `.github/ISSUE_TEMPLATE/dependency-upgrade.yml`
   - `.github/workflows/checks.yml`
   - `.github/workflows/claude-repair.yml`
   - `.github/workflows/dependency-upgrade.yml`

3. Commit and push the copied files to `main`:

   ```shell
   git add .github && git commit -qm "Copy the upgrade and repair workflows from parcel-api" && git push -q
   ```

4. Open the teammate's pull request from `job-priority`:

   ```shell
   gh pr create -B main -H job-priority -t "Add a priority to queued jobs" -b "Queued jobs can carry a priority."
   ```

   GitHub CLI prints the new pull request URL (`#1`).

5. Wait for the `Checks` runs on GitHub Actions to finish (about eight and a half minutes):

   ```shell
   sleep 30 && until gh run list --json status -q 'all(.[]; .status=="completed")' | grep -q true; do sleep 10; done
   ```

6. Open `dispatch-worker` on GitHub in your browser and click **Pull requests**. Pull request `#1` (`Add a priority to queued jobs`) shows a red X with `2/3` checks passing. Open pull request `#1`, click **Files changed**, and scroll to `src/worker.ts`: line 13 returns `"low"` from `jobPriority(job: Job): number`, with the inline failure `Type 'string' is not assignable to type 'number'.` under `Checks / typecheck`.

7. Click **Actions**. The failed `Checks` run (`Add a priority to queued jobs`) sits on top above the green `Copy the upgrade and repair workflows from parcel-api` run. **Claude Repair** appears in the left sidebar with zero runs.

8. Open the failed `Add a priority to queued jobs` run to inspect the job times. You should see `Status` `Failure`, `lint` green (a few seconds), `typecheck` red X (a few seconds), and `unit` green (over eight minutes).

### 2. Match the check name in `claude-repair.yml`

1. Open `dispatch-worker` in Visual Studio Code, then open `.github/workflows/checks.yml` (line 1 shows `name: Checks`) and `.github/workflows/claude-repair.yml` (line 5 shows `workflows: ["CI"]`).

2. On line 5 of `.github/workflows/claude-repair.yml`, replace `CI` with `Checks` so line 5 reads:

   ```yaml
       workflows: ["Checks"]
   ```

   Save `.github/workflows/claude-repair.yml`.

3. Commit and push only `claude-repair.yml` to `main` (GitHub reads `workflow_run` workflows from `main`):

   ```shell
   git add .github/workflows/claude-repair.yml && git commit -qm "Watch Checks in Claude Repair" && git push -q
   ```

4. Back on pull request `#1`'s failed `Checks` run in your browser, click **Re-run jobs**, then **Re-run failed jobs**. Confirm only `typecheck` is listed, then click the green **Re-run jobs** button. The page switches through `Queued` and `In progress` to `Failure` in about 15 seconds.

5. Click **Actions**, then click **Claude Repair** in the left sidebar. You should see **Claude Repair #1** as the sole repair run (either still running or already green in about a minute, pushing a fix commit to pull request `#1`).

### 3. Raise the upgrade time limit in `dependency-upgrade.yml`

1. Submit the shared upgrade request (issue `#2`):

   ```shell
   gh issue create -t "Upgrade: winston to 3" -l dependency-upgrade -F ~/upgrade-issue.md
   ```

2. Wait for **Dependency Upgrade #1** to finish (about 15 minutes):

   ```shell
   sleep 30 && until gh run list --workflow "Dependency Upgrade" --limit 1 --json status -q '.[0].status=="completed"' | grep -q true; do sleep 20; done
   ```

3. In your browser, click **Actions** > **Dependency Upgrade** and open **Upgrade: winston to 3 #1**. Because `unit` takes over eight minutes and the request runs `npm test` both before and after upgrading, the job hits the copied 15-minute limit and cancels with no pull request opened. Scroll down to **Annotations** to see `The job has exceeded the maximum execution time of 15m0s` and `The operation was canceled.`

4. In Visual Studio Code, open `.github/workflows/dependency-upgrade.yml`. Change line 19 from `timeout-minutes: 15` to `timeout-minutes: 30` and save. Leave line 51 (`--max-turns 40`) and line 52 (`--max-budget-usd 1.50`) unchanged; slower tests burn minutes, not turns or API spend.

5. Commit and push only `dependency-upgrade.yml` to `main`:

   ```shell
   git add .github/workflows/dependency-upgrade.yml && git commit -qm "Raise upgrade timeout to 30 minutes" && git push -q
   ```

6. Submit the identical upgrade request again (issue `#3`):

   ```shell
   gh issue create -t "Upgrade: winston to 3" -l dependency-upgrade -F ~/upgrade-issue.md
   ```

7. Wait for **Dependency Upgrade #2** (about 18 to 20 minutes) and the pull request's `Checks` run to finish:

   ```shell
   sleep 30 && until gh run list --workflow "Dependency Upgrade" --limit 1 --json status -q '.[0].status=="completed"' | grep -q true; do sleep 20; done && sleep 20 && until gh run list --workflow "Checks" --limit 1 --json status -q '.[0].status=="completed"' | grep -q true; do sleep 15; done
   ```

8. In your browser, click **Actions** > **Dependency Upgrade** and open **Upgrade: winston to 3 #2**. You should see `Status` `Success` (about 18 to 20 minutes).

9. Click **Pull requests** and open pull request `#4` (`Upgrade winston to 3`; the exact title Claude Code chooses can vary). Open **Files changed** and toggle the file-tree drawer beside **All commits**: you should see 3 changed files (`src/logger.ts`, deleted `src/winston.d.ts`, and `package.json`), with `package-lock.json` missing.

10. Click **Actions** and open pull request `#4`'s failed `Checks` run. All three jobs (`lint`, `typecheck`, and `unit`) fail in under 30 seconds. Click `lint`, search logs for `EUSAGE`, and you should see `npm error code EUSAGE` with `Invalid: lock file's winston@2.4.7 does not satisfy winston@3.x.x` (the exact `winston` 3 version depends on the latest npm release). Note that `Claude Repair` also runs once in the background on the failure and pushes no changes because the repair workflow's tool list omits `Bash`.

### 4. Remove the file restriction in `dependency-upgrade.yml`

1. Close pull request `#4` without merging so `main` stays on `winston` `2.4.7` in both `package.json` and `package-lock.json` (use your pull request number if different):

   ```shell
   gh pr close 4
   ```

2. In Visual Studio Code, open `.github/workflows/dependency-upgrade.yml` and go to line 37:

   ```text
   Modify only package.json and files under src/ to satisfy the upgrade request, then run only the acceptance checks listed in the issue.
   ```

   Replace line 37 with:

   ```text
   Run only the acceptance checks listed in the issue.
   ```

   Save `.github/workflows/dependency-upgrade.yml`. Removing the edit limit lets Claude Code update `package-lock.json` alongside `package.json`.

3. Commit and push only the prompt change to `main`:

   ```shell
   git add .github/workflows/dependency-upgrade.yml && git commit -qm "Remove file restriction from upgrade prompt" && git push -q
   ```

4. Submit the identical upgrade request a third time (issue `#5`):

   ```shell
   gh issue create -t "Upgrade: winston to 3" -l dependency-upgrade -F ~/upgrade-issue.md
   ```

5. Wait for **Dependency Upgrade #3** (about 18 to 20 minutes) and the pull request's `Checks` run (about 8 to 9 minutes) to finish:

   ```shell
   sleep 30 && until gh run list --workflow "Dependency Upgrade" --limit 1 --json status -q '.[0].status=="completed"' | grep -q true; do sleep 20; done && sleep 20 && until gh run list --workflow "Checks" --limit 1 --json status -q '.[0].status=="completed"' | grep -q true; do sleep 15; done
   ```

6. In your browser, click **Actions** > **Dependency Upgrade** and open **Upgrade: winston to 3 #3**. You should see `Status` `Success`.

7. Click **Pull requests** and open pull request `#6` (`Upgrade winston to ^3.0.0`; the exact title Claude Code chooses can vary). Pull request `#6` should show a green checkmark. Open **Files changed** and open the file-tree drawer: you should see 4 changed files (`src/logger.ts`, deleted `src/winston.d.ts`, `package-lock.json`, and `package.json`).

8. Click **Actions** and open pull request `#6`'s green `Checks` run. `Status` is `Success`, with `lint`, `typecheck`, and `unit` all green (`unit` takes over eight minutes). `Claude Repair` logs a skipped run because the checks passed.

## Clean up

1. Delete the `dispatch-worker` repository on GitHub. Open `dispatch-worker`, click **Settings**, scroll to **Danger Zone**, and click **Delete this repository**. Deleting the repository removes the repository's issues, pull requests, workflow runs, `agent` environment, and both stored secrets.
2. Delete the shared issue file (and remove the copied `parcel-api`, `dispatch-worker`, and `dispatch-worker-job-priority` folders when you're done):

   ```shell
   rm -f ~/upgrade-issue.md
   ```

3. Delete the fine-grained personal access token at <https://github.com/settings/personal-access-tokens>.
4. If you created an API key only for this demo, delete the key at <https://platform.claude.com>. Deleting the GitHub repository doesn't cancel an Anthropic API key.
5. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, click **Configure** next to Claude, and uninstall the app.
