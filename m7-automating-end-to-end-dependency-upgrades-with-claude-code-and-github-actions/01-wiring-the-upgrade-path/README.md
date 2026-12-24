# Wiring the upgrade path

## What this demo shows

You'll build a GitHub Actions workflow where Claude Code, Anthropic's coding agent, takes a dependency upgrade from a
complete request to a pull request that's ready for a person to approve. Then you'll file an incomplete request and see
that Claude never starts.

## What you need

- A macOS or Linux terminal. On Windows, use Windows Subsystem for Linux (WSL).
- Git 2.31 or later
- GitHub CLI (`gh`) 2.3 or later
- Google Chrome or another current web browser
- A GitHub account. A free one works. The repository you'll make is public, so GitHub doesn't charge for its workflow runs.
- A Claude Console account with API credit, and an API key you create at <https://platform.claude.com>. Anthropic charges
  for the tokens Claude uses each time it runs. Claude doesn't run in the steps below, so they cost nothing.

Claude starts only if you fill in the upgrade form and submit it. If you don't plan to do that, you can skip the API key
and the whole **Connect Claude** section.

## Set up

You'll make your own `parcel-api-upgrades` repository. It holds parcel-api, a small package-delivery service that uses
version 2.4.7 of `winston`, a logging library.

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
   git commit -m "Require a code owner's approval"
   ```

7. Create a public repository in your account and push the commit to it:

   ```shell
   gh repo create parcel-api-upgrades --public --source=. --remote=origin --push
   ```

8. Create the four labels the workflows use:

   ```shell
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=dependency-upgrade -f color=0e8a16
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-attempt-1 -f color=fbca04
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-attempt-2 -f color=d93f0b
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-limit-reached -f color=b60205
   ```

   Type `{owner}` and `{repo}` exactly as they are. The GitHub CLI fills them in.

### Connect Claude

1. Open <https://github.com/apps/claude> and install the Claude GitHub App on your own account. Choose **Only select
   repositories** and pick `parcel-api-upgrades`. If you already have the app, click **Configure** instead and make sure
   it covers `parcel-api-upgrades`.

2. Create the `agent` environment, then store your API key in it. Paste the key when the second command asks for it:

   ```shell
   gh api --silent -X PUT 'repos/{owner}/{repo}/environments/agent'
   gh secret set ANTHROPIC_API_KEY --env agent
   ```

3. Open <https://github.com/settings/personal-access-tokens/new> and make a fine-grained personal access token. Under
   **Repository access**, choose **Only select repositories** and pick `parcel-api-upgrades`. Under the repository
   permissions, set **Contents** to **Read and write**.

4. Store that token as a second secret, and paste it when asked. The repair workflow uses it to push a fix:

   ```shell
   gh secret set REPAIR_TOKEN
   ```

### Protect the main branch

Every pull request needs a passing `test` check and the code owner's approval. Run this to add that rule:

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

GitHub doesn't let you approve your own pull request. You're working alone here, so `enforce_admins` is `false`, which lets
you merge your own change later. On a team, set it to `true` and have a teammate approve.

## Steps

### 1. Add the upgrade form

Create the issue form with its first two fields, the package name and the target version:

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

Then add the fields for what the new version breaks and for the checks that prove the upgrade worked:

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

Neither command prints anything. All four fields are required, so nobody can submit the form half empty.

### 2. Copy the comment workflow

Copy the workflow that answers `@claude` comments, and print the part you're keeping:

```shell
cp .github/workflows/claude.yml .github/workflows/dependency-upgrade.yml && sed -n '9,26p' .github/workflows/dependency-upgrade.yml
```

You should see the job's permissions, the condition that lets only a maintainer start it, and `timeout-minutes: 15`.

### 3. Start it from a new issue

Change the workflow's name, and start it when someone opens an issue:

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

You should see `Applied patch .github/workflows/dependency-upgrade.yml cleanly.` Each patch in the next four steps ends
with the same line. The patches build on each other, so run them in order.

### 4. Accept only the form, from a maintainer

Run the job only when the issue has the form's label and a maintainer opened it:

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

### 5. Give Claude its instructions

Replace the step that logs the comment with a prompt. It points Claude to the issue and limits which files it can change:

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

### 6. Allow more turns

Raise the turn limit from 25 to 40, and let Claude run any `npm` command. The spending limit stays at $1.50 a run:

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

### 7. Tell the reviewer what changed

Have Claude start every pull request with three sections:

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

### 8. Let the repair workflow help Claude

1. Print the Claude step in the repair workflow:

   ```shell
   sed -n '/name: Repair with/,/claude_args/p' .github/workflows/claude-repair.yml
   ```

   You should see an API key, a prompt, and `claude_args:`. Nothing there lets a bot account start a repair, and Claude
   opens its pull requests from one.

2. Look for the repair limit and the setting that allows bots:

   ```shell
   grep -nE 'MAX_REPAIR_ATTEMPTS:|allowed_bots' .github/workflows/claude-repair.yml
   ```

   Only `MAX_REPAIR_ATTEMPTS: "2"` prints, so Claude gets two tries and no bot is allowed yet.

Then add the line that lets Claude's account start a repair:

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

You should see `Applied patch .github/workflows/claude-repair.yml cleanly.`

### 9. Merge your changes

1. Push the three files on a branch and open a pull request:

   ```shell
   git checkout -b add-upgrade-workflow
   git add .github
   git commit -m "Start dependency upgrades from an issue form"
   git push -u origin add-upgrade-workflow
   gh pr create --base main --title "Start dependency upgrades from an issue form" --body "Adds the upgrade form and its workflow, and lets the repair workflow run on Claude's pull requests."
   ```

2. Wait for the pull request's `test` check. Run this every few seconds until `test` says `pass`. Right after you open the
   pull request, it can say there are no checks yet:

   ```shell
   gh pr checks
   ```

3. Merge it. `--admin` skips the approval you can't give yourself:

   ```shell
   gh pr merge --squash --admin --delete-branch
   ```

### 10. Check who approves

In your browser, open your repository's **Settings**, click **Branches**, and click **Edit** next to the rule for `main`.
**Require review from Code Owners** is checked, and `test` is listed under **Status checks that are required**. Claude's
upgrade pull requests have to pass the same rule.

### 11. Ask without the form

1. Go to **Issues** and click **New issue**. **Dependency Upgrade** is listed above **Blank issue**.

2. Click **Dependency Upgrade**. The title starts with `Upgrade:`, the four fields are required, and the form adds the
   `dependency-upgrade` label. Leave without submitting it, because a complete request starts Claude.

3. Click **New issue** again, and this time choose **Blank issue**. Give it this title and create it:

   ```text
   Please upgrade the logging library
   ```

   The new issue says **No labels**.

4. Wait about 20 seconds, then click **Actions**. The newest run is **Please upgrade the logging library**, from
   `Dependency Upgrade #1`, with the skipped icon beside it.

5. Click that run. **Status** says **Skipped**, and so does the icon beside the `upgrade` job. Claude never started.

## Clean up

1. Delete the repository. On GitHub, open `parcel-api-upgrades`, go to **Settings**, scroll to **Danger Zone**, and click
   **Delete this repository**. That removes its issues, runs, and stored secrets too.
2. If you made a personal access token, delete it at <https://github.com/settings/personal-access-tokens>.
3. If you made an API key only for this demo, delete it in the Claude Console. Deleting the repository doesn't cancel it.
4. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, click
   **Configure** next to Claude, and uninstall it.
