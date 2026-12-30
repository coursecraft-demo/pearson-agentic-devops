# Wiring the upgrade path

## What this demo shows

You'll build a GitHub Actions workflow where Claude Code, Anthropic's coding agent, takes a dependency upgrade from a
complete request to a pull request that's ready for a person to approve. You'll watch a vague `@claude` comment start
Claude unprepared, require upgrade details on a labeled form that blocks blank fields and skips unlabeled issues, let
the repair workflow run on Claude's bot pull requests against the same failing change, and confirm branch protection
still requires passing tests and a code owner's approval.

## What you need

- A macOS or Linux terminal. On Windows, use Windows Subsystem for Linux (WSL).
- Git 2.31 or later
- GitHub CLI (`gh`) 2.97 or later
- Google Chrome or another current web browser
- A GitHub account. A free GitHub account works. The repository you'll create is public, so GitHub doesn't charge for
  workflow runs.
- A Claude Console account with API credit, and an API key you create at <https://platform.claude.com>. Anthropic charges
  for the tokens Claude uses each time a workflow runs Claude Code (the vague comment run until you cancel the run, the
  first labeled upgrade run, the second labeled upgrade run, and the repair run after you allow Claude's bot).

GitHub Actions installs Node.js 22 when CI runs, so you don't need Node.js installed on your computer.

## Set up

You'll create your own public `parcel-api-upgrades` repository on GitHub. `parcel-api-upgrades` holds `parcel-api`, a
small TypeScript package-delivery service on version 2.4.7 of `winston`, a logging library.

### Put the project on GitHub

1. Copy the `files/parcel-api` folder to a place you can edit. Make sure the hidden `.github` folder comes with the copy.

2. Open a terminal inside your copy of `parcel-api`. Run every command on this page from that folder.

3. Sign in to GitHub. Choose **HTTPS**, and say yes when GitHub CLI offers to authenticate Git. The `workflow` scope
   lets you push workflow files:

   ```shell
   gh auth login --hostname github.com --web --scopes workflow
   ```

4. If you've never used Git on this computer, set your Git name and email:

   ```shell
   git config --global user.name "<your name>"
   git config --global user.email "<your email>"
   ```

5. Make yourself the code owner of every file. Replace `<your GitHub username>` before running the command:

   ```shell
   echo '* @<your GitHub username>' > .github/CODEOWNERS
   ```

6. Commit the starting files on a `main` branch:

   ```shell
   git init --initial-branch main
   git add .
   git commit -m "Require a code owner's approval"
   ```

7. Create a public repository under your GitHub account and push the commit to `main`:

   ```shell
   gh repo create parcel-api-upgrades --public --description "The platform team's package-delivery service." --source=. --remote=origin --push
   ```

8. Set the default workflow token permissions to read-only and turn off pull-request approvals by workflows:

   ```shell
   gh api --silent -X PUT 'repos/{owner}/{repo}/actions/permissions/workflow' -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
   ```

9. Create the four labels the workflows use (keep `{owner}` and `{repo}` as written so GitHub CLI fills them in):

   ```shell
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=dependency-upgrade -f color=0e8a16
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-attempt-1 -f color=fbca04
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-attempt-2 -f color=d93f0b
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-limit-reached -f color=b60205
   ```

### Connect Claude

1. Open <https://github.com/apps/claude> and install the Claude GitHub App on your GitHub account. Choose **Only select
   repositories** and pick `parcel-api-upgrades`. If the Claude GitHub App is already installed, click **Configure** and
   confirm `parcel-api-upgrades` is selected.

2. Create the `agent` environment and store your Anthropic API key inside the `agent` environment. Paste your key when
   the second command prompts for input:

   ```shell
   gh api --silent -X PUT 'repos/{owner}/{repo}/environments/agent'
   gh secret set ANTHROPIC_API_KEY --env agent
   ```

3. Open <https://github.com/settings/personal-access-tokens/new> and create a fine-grained personal access token. Under
   **Repository access**, choose **Only select repositories** and pick `parcel-api-upgrades`. Under repository
   permissions, set **Contents** to **Read and write**.

4. Store that token as the `REPAIR_TOKEN` repository secret so the repair workflow can push a fix. Paste the token when
   prompted:

   ```shell
   gh secret set REPAIR_TOKEN
   ```

### Protect `main` and create the starting issue

1. Wait for the `CI` workflow run on your first push to `main` to pass and the `Claude Repair` workflow run to skip.

2. Add the classic branch protection rule requiring a passing `test` check on an up-to-date branch, one approval, and a
   code owner's review:

   ```shell
   gh api --silent -X PUT 'repos/{owner}/{repo}/branches/main/protection' --input - <<'EOF'
   {
     "required_status_checks": { "strict": true, "contexts": ["test"] },
     "enforce_admins": false,
     "required_pull_request_reviews": {
       "dismiss_stale_reviews": true,
       "require_code_owner_reviews": true,
       "required_approving_review_count": 1
     },
     "restrictions": null
   }
   EOF
   ```

   GitHub won't let you approve your own pull request. Because you're working solo, `enforce_admins` is `false` so you
   can merge your own workflow pull requests with `--admin` below. On a team, set `enforce_admins` to `true` so
   maintainers also need a teammate's approval.

3. Create issue #1 with no labels and no comments:

   ```shell
   gh issue create --title "Logging upgrade" --body "A logging upgrade is due."
   ```

   Issue #1 opens with the title `Logging upgrade`, the body `A logging upgrade is due.`, and **No labels**.

## Steps

### 1. Try the comment path

1. Open issue #1 (`Logging upgrade`) on GitHub, paste this text into the comment box, and post the comment
   (`Command-Return` on macOS, `Control-Return` on Linux or WSL, or click **Comment**):

   ```text
   @claude please upgrade the logging library
   ```

   The comment asks for an upgrade with no target version, breaking changes, or acceptance checks.

2. Click **Actions** right away. (After Claude posts a comment on issue #1, a skipped `Claude Code #2` run appears above
   `Claude Code #1`.) `Logging upgrade` tops the list as `Claude Code #1` (`Queued`, then `In progress`).

3. Open `Logging upgrade` (`Claude Code #1`) and click the `claude` job under **All jobs**. If the **Run Claude Code**
   step is closed, click **Run Claude Code** to expand the step. GitHub may already have the step open while the job
   runs, and a click would close the step.

4. Press `Command-F` (macOS) or `Control-F` (Linux or WSL) and search for:

   ```text
   Issue Title:
   ```

   The startup brief shows `Issue Title: Logging upgrade`, `Issue Labels: none`, `A logging upgrade is due.`, and
   `No comments`. Claude started without a target version, breaking changes, or acceptance checks.

5. On the `Claude Code #1` run page, click **Cancel workflow** so Claude stops without finishing the vague request. Wait
   until the run finishes canceling.

6. If the run pushed a `claude/*` branch before stopping, delete any `claude/*` branch (nothing prints if no branch
   exists):

   ```shell
   gh api 'repos/{owner}/{repo}/branches?per_page=100' -q '.[].name | select(startswith("claude/"))' | while IFS= read -r branch; do
     gh api -X DELETE "repos/{owner}/{repo}/git/refs/heads/$branch"
   done
   ```

### 2. Add the upgrade form

Create the issue form's first half with the `Package name` and `Target version` fields, both required:

```shell
mkdir -p .github/ISSUE_TEMPLATE && cat > .github/ISSUE_TEMPLATE/dependency-upgrade.yml <<'EOF'
name: Dependency Upgrade
description: Ask Claude Code for a dependency upgrade
title: "Upgrade: "
labels: ["dependency-upgrade"]
body:
  - type: input
    id: package
    attributes:
      label: Package name
      placeholder: winston
    validations:
      required: true
  - type: input
    id: version
    attributes:
      label: Target version
      placeholder: "3"
    validations:
      required: true
EOF
```

Add the form's second half with the `Breaking-change notes` and `Acceptance checks` fields, both required:

```shell
cat >> .github/ISSUE_TEMPLATE/dependency-upgrade.yml <<'EOF'
  - type: textarea
    id: breaking_changes
    attributes:
      label: Breaking-change notes
      description: What the new version removes or changes
    validations:
      required: true
  - type: textarea
    id: acceptance_checks
    attributes:
      label: Acceptance checks
      description: The checks that prove the upgrade worked
    validations:
      required: true
EOF
```

Neither command prints anything. All four fields now have `required: true`, and submitting the form adds the
`dependency-upgrade` label.

### 3. Copy the comment workflow

Copy the existing `@claude` comment workflow into `.github/workflows/dependency-upgrade.yml` and inspect the settings
you're keeping:

```shell
cp .github/workflows/claude.yml .github/workflows/dependency-upgrade.yml && sed -n '9,26p' .github/workflows/dependency-upgrade.yml
```

You should see the job condition, `timeout-minutes: 15`, the scoped `GITHUB_TOKEN` permissions, and `id-token: write`
(which reuses the installed Claude GitHub App without a new setup step).

### 4. Change the workflow name and trigger

```shell
git apply -v <<'EOF'
--- a/.github/workflows/dependency-upgrade.yml
+++ b/.github/workflows/dependency-upgrade.yml
@@ -1,9 +1,7 @@
-name: Claude Code
+name: Dependency Upgrade
 
 on:
-  issue_comment:
-    types: [created]
-  pull_request_review_comment:
-    types: [created]
+  issues:
+    types: [opened]
 
 permissions:
EOF
```

You should see `Applied patch .github/workflows/dependency-upgrade.yml cleanly.` The patches in steps 4 through 8 build
on each other, so run them in order.

### 5. Accept only labeled issues from a maintainer

```shell
git apply -v <<'EOF'
--- a/.github/workflows/dependency-upgrade.yml
+++ b/.github/workflows/dependency-upgrade.yml
@@ -10,7 +10,7 @@
 jobs:
-  claude:
+  upgrade:
     if: >-
-      contains(github.event.comment.body, '@claude') &&
+      contains(github.event.issue.labels.*.name, 'dependency-upgrade') &&
       contains(fromJSON('["OWNER","MEMBER","COLLABORATOR"]'),
-      github.event.comment.author_association)
+      github.event.issue.author_association)
     runs-on: ubuntu-latest
EOF
```

Git prints `Applied patch .github/workflows/dependency-upgrade.yml cleanly.`

### 6. Swap comment logging for a fixed prompt

```shell
git apply -v <<'EOF'
--- a/.github/workflows/dependency-upgrade.yml
+++ b/.github/workflows/dependency-upgrade.yml
@@ -28,6 +28,2 @@
           persist-credentials: false
-      - name: Log the comment
-        env:
-          COMMENT: ${{ github.event.comment.body }}
-        run: echo "$COMMENT"
       - name: Run Claude Code
@@ -36,2 +32,9 @@
           anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
+          track_progress: true
+          prompt: |
+            In ${{ github.repository }}, do the upgrade requested in
+            issue #${{ github.event.issue.number }}.
+            Modify only package.json and files under src/, then run
+            the issue's acceptance checks.
+            Open a pull request when the acceptance checks pass.
           settings: |
EOF
```

Git prints `Applied patch .github/workflows/dependency-upgrade.yml cleanly.` The fixed prompt names only the repository
and issue number, keeping untrusted issue text out of the prompt, and limits edits to `package.json` and `src/`.

### 7. Raise the turn limit and allow npm commands

```shell
git apply -v <<'EOF'
--- a/.github/workflows/dependency-upgrade.yml
+++ b/.github/workflows/dependency-upgrade.yml
@@ -47,6 +47,6 @@
           claude_args: >-
-            --max-turns 25
+            --max-turns 40
             --max-budget-usd 1.50
             --permission-mode acceptEdits
-            --allowedTools "Bash(npm test)"
+            --allowedTools "Bash(npm *)"
             --disallowedTools "WebFetch,WebSearch"
EOF
```

Git prints `Applied patch .github/workflows/dependency-upgrade.yml cleanly.` `--max-turns 40` sits above the unchanged
`--max-budget-usd 1.50`, and Claude can run `npm` commands for installs, builds, and tests.

### 8. Add the pull-request summary instruction

```shell
git apply -v <<'EOF'
--- a/.github/workflows/dependency-upgrade.yml
+++ b/.github/workflows/dependency-upgrade.yml
@@ -50,3 +50,6 @@
             --permission-mode acceptEdits
-            --allowedTools "Bash(npm *)"
+            --allowedTools "Bash(npm *)" "Bash(gh pr *)"
             --disallowedTools "WebFetch,WebSearch"
+            --append-system-prompt "Open the pull request with
+            gh pr create. Start its body with three sections:
+            What Changed, Checks Run, and Needs Human Review."
EOF
```

Git prints `Applied patch .github/workflows/dependency-upgrade.yml cleanly.`

### 9. Merge only the form and upgrade workflow

Leave `.github/workflows/claude-repair.yml` unchanged so you can see the repair workflow refuse Claude's bot account
before editing `.github/workflows/claude-repair.yml`.

1. Commit only the form and upgrade workflow on a new branch and open a pull request:

   ```shell
   git checkout -b add-upgrade-workflow
   git add -- .github/ISSUE_TEMPLATE/dependency-upgrade.yml .github/workflows/dependency-upgrade.yml
   git commit -m "Add dependency upgrade form and workflow"
   git push -u origin add-upgrade-workflow
   gh pr create --base main --head add-upgrade-workflow \
     --title "Add dependency upgrade form and workflow" \
     --body "Adds the dependency upgrade issue form and its maintainer-only, label-gated workflow."
   ```

2. Check the pull request until `test` reports `pass` (right after opening, GitHub may report no checks yet):

   ```shell
   gh pr checks
   ```

3. Merge the pull request and update your local `main` branch:

   ```shell
   gh pr merge add-upgrade-workflow --squash --admin --delete-branch
   git checkout main && git pull --ff-only
   ```

4. Wait for the `CI` run on `main` to pass and the `Claude Repair` run to skip before opening the issue form.

### 10. Test the incomplete form and an unlabeled blank issue

1. On GitHub, open **Issues**, click **New issue**, and choose **Dependency Upgrade**. The form starts with `Upgrade:`
   in the title and applies the `dependency-upgrade` label.

2. Select the `Upgrade:` title text, replace the title with:

   ```text
   Please upgrade the logging library
   ```

   Leave all four body fields blank and press `Command-Return` (macOS) or `Control-Return` (Linux or WSL), or click
   **Create**. GitHub displays `Field can not be empty` under **Package name** and **Target version**, and keeps the form
   open with **Create** still visible.

3. Click **Choose a different template**. GitHub opens the **Discard changes?** dialog with **Keep editing** and
   **Close and discard**.

4. Click **Close and discard**. GitHub returns to the template chooser listing **Dependency Upgrade** above
   **Blank issue**.

5. Click **Blank issue**. An empty issue opens with **Title** focused and **No labels**.

6. Enter the same title and submit the blank issue:

   ```text
   Please upgrade the logging library
   ```

   The new issue (issue #3 if you haven't opened extra issues or pull requests) opens with **No description provided.**
   and **No labels**.

7. Wait 20 seconds on that issue page so the skipped run finishes, then click **Actions**. `Please upgrade the logging
   library` tops the list as `Dependency Upgrade #1`, with the skipped icon.

8. Click `Please upgrade the logging library`. The run page shows **Status** as **Skipped** and the `upgrade` job
   skipped in `0s`.

### 11. Watch Claude Repair refuse Claude's bot account

1. File the first labeled `Dependency Upgrade` test issue. Filing this issue runs Claude Code and uses API credit:

   ```shell
   gh issue create \
     --title "Upgrade: winston to 3.17.0" \
     --label "dependency-upgrade" \
     --body-file - <<'EOF'
   ### Package name

   winston

   ### Target version

   3.17.0

   ### Breaking-change notes

   Pin `winston` to exact version `3.17.0` in `package.json` and remove `@types/winston` (winston 3 ships its own types). Update `src/logger.ts` from `new winston.Logger(...)` to `winston.createLogger(...)`. Leave `scripts/log-smoke.ts` untouched.

   ### Acceptance checks

   - `npm run build`
   - `npm test`
   EOF
   ```

2. Wait for the `Dependency Upgrade` workflow run to finish and open a pull request from `claude[bot]` changing
   `package.json` and `src/logger.ts`. Note that pull request's number for step 13.

3. Wait for `CI` to fail on that pull request and for the matching `Claude Repair` run (`Repair <branch name>`) to
   finish.

4. Open the pull request's failed `test` check and expand **Run npx tsc --noEmit -p tsconfig.scripts.json**. You should
   see:

   ```text
   scripts/log-smoke.ts(4,11): error TS2339: Property 'setLevels' does not exist on type 'typeof winston'.
   ```

5. Open **Actions**, click the matching `Claude Repair` run, and open the `repair` job log. You should see:

   - `Actor is a GitHub App: claude[bot]`
   - `Actor type: Bot`
   - `Error: Action failed with error: Workflow initiated by non-human actor: claude (type: Bot). Add bot to allowed_bots list or use '*' to allow all bots.`

### 12. Inspect the repair workflow and allow Claude's bot

1. Print the repair workflow's trigger, same-repository pull-request gate, and two-attempt limit:

   ```shell
   sed -n '4,14p;32p' .github/workflows/claude-repair.yml
   ```

   You should see `on: workflow_run` on `CI` (`types: [completed]`), the `if:` gate checking `conclusion == 'failure'`,
   `event == 'pull_request'`, and `head_repository.full_name == github.repository`, and `MAX_REPAIR_ATTEMPTS: "2"`.

2. Print the repair workflow's Claude step:

   ```shell
   sed -n '/name: Repair with/,/claude_args/p' .github/workflows/claude-repair.yml
   ```

   The step lists `anthropic_api_key`, `prompt`, and `claude_args:`, with no `allowed_bots` line.

3. Add `allowed_bots: "claude"` under `anthropic_api_key`:

   ```shell
   git apply -v <<'EOF'
   --- a/.github/workflows/claude-repair.yml
   +++ b/.github/workflows/claude-repair.yml
   @@ -56,2 +56,3 @@
              anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
   +          allowed_bots: "claude"
              prompt: |
   EOF
   ```

   Git prints `Applied patch .github/workflows/claude-repair.yml cleanly.`

### 13. Merge the repair workflow change and compare the second run

1. Commit `.github/workflows/claude-repair.yml` on a new branch and open a pull request:

   ```shell
   git checkout -b allow-claude-repair-bot
   git add -- .github/workflows/claude-repair.yml
   git commit -m "Allow claude bot in repair workflow"
   git push -u origin allow-claude-repair-bot
   gh pr create --base main --head allow-claude-repair-bot \
     --title "Allow claude bot in repair workflow" \
     --body "Adds allowed_bots: \"claude\" so Claude Repair runs on Claude's pull requests."
   ```

2. Check the pull request until `test` reports `pass`:

   ```shell
   gh pr checks
   ```

3. Merge the pull request and update your local `main` branch:

   ```shell
   gh pr merge allow-claude-repair-bot --squash --admin --delete-branch
   git checkout main && git pull --ff-only
   ```

4. Wait for the `CI` run on `main` to pass and the `Claude Repair` run to skip.

5. Close the first comparison pull request (replace `<first PR number>` with the number from step 11):

   ```shell
   gh pr close <first PR number>
   ```

6. File the second labeled `Dependency Upgrade` test issue with the same upgrade request. This runs Claude Code to open a
   fresh pull request and again in `Claude Repair`, using API credit:

   ```shell
   gh issue create \
     --title "Upgrade: winston to 3.17.0" \
     --label "dependency-upgrade" \
     --body-file - <<'EOF'
   ### Package name

   winston

   ### Target version

   3.17.0

   ### Breaking-change notes

   Pin `winston` to exact version `3.17.0` in `package.json` and remove `@types/winston` (winston 3 ships its own types). Update `src/logger.ts` from `new winston.Logger(...)` to `winston.createLogger(...)`. Leave `scripts/log-smoke.ts` untouched.

   ### Acceptance checks

   - `npm run build`
   - `npm test`
   EOF
   ```

7. Wait for the new pull request from `claude[bot]` to fail `CI` and for the matching `Claude Repair` run to finish.

8. Open the new pull request's failed `test` check and expand **Run npx tsc --noEmit -p tsconfig.scripts.json**. You
   should see the same `scripts/log-smoke.ts(4,11): error TS2339: Property 'setLevels' does not exist on type 'typeof winston'.`
   error.

9. Open the matching `Claude Repair` run's `repair` job log and expand **Repair with Claude Code**. GitHub keeps the steps
   of a passed job closed. You should see
   `Actor claude[bot] is in allowed_bots list, skipping human actor check`, followed by git setup, installing Claude
   Code, and Claude Code initializing against the failed run.

### 14. Check who approves merges to `main`

On GitHub, open your repository's **Settings**, click **Branches**, and click **Edit** next to the branch protection rule
for `main`. **Require review from Code Owners** is checked, and `test` is listed under **Status checks that are
required**. Every upgrade pull request waits for both before merging.

## Clean up

1. Delete the `parcel-api-upgrades` repository. On GitHub, open `parcel-api-upgrades`, go to **Settings**, scroll to
   **Danger Zone**, and click **Delete this repository**. Deleting `parcel-api-upgrades` removes its issues, pull
   requests, workflow runs, and stored secrets too.
2. If you created a personal access token for this demo, delete the token at
   <https://github.com/settings/personal-access-tokens>.
3. If you created an Anthropic API key only for this demo, delete the key in the Claude Console. Deleting the GitHub
   repository doesn't cancel the API key.
4. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, click
   **Configure** next to Claude, and uninstall the Claude GitHub App.
