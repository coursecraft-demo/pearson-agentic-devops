# Gating dispatch-worker

## What this demo shows

You'll make a repository hold a coding agent's pull requests until the repository's own checks pass and its owner
approves. You'll also set a flaky test aside first, so a random failure can't block a good upgrade.

## What you need

- A macOS or Linux terminal. On Windows, use Windows Subsystem for Linux (WSL).
- Git 2.31 or later
- GitHub CLI (`gh`) 2.53 or later
- Node.js 22.1 or later, which includes npm
- Google Chrome or another current web browser
- A GitHub account. A free one works. The repository you'll make is public, so GitHub doesn't charge for its workflow runs.
- A Claude Console account with API credit, and an API key you create at <https://platform.claude.com>. Anthropic charges
  for the tokens Claude Code uses. The upgrade in this demo costs about 50 cents, and the workflow stops Claude Code at
  $1.50. If a check fails on the pull request, Claude Code gets up to two tries to fix it, at $1.00 or less each.

## Set up

You'll make your own `dispatch-worker` repository. It holds a small job-processing service that uses version 2.4.7 of
`winston`, a logging library. Its upgrade workflows are already in place.

### Put the project on GitHub

1. Copy the `files/dispatch-worker` folder and the `files/upgrade-request.md` file to the same place, side by side,
   somewhere you can edit them. Make sure the hidden `.github` folder comes along.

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
   git commit -m "Add dispatch-worker service and upgrade workflows"
   ```

6. Create a public repository in your account and push the commit to it:

   ```shell
   gh repo create dispatch-worker --public --source=. --remote=origin --push
   ```

   The push starts the repository's checks. The `unit` check may fail, because the flaky test is still in it. You'll take
   care of that in the first step.

7. Create the four labels the workflows use:

   ```shell
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=dependency-upgrade -f color=0e8a16
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-attempt-1 -f color=fbca04
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-attempt-2 -f color=d93f0b
   gh api --silent 'repos/{owner}/{repo}/labels' -f name=repair-limit-reached -f color=b60205
   ```

   Type `{owner}` and `{repo}` exactly as they are. The GitHub CLI fills them in.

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

4. Store that token as a second secret, and paste it when asked. The repair workflow uses it to push a fix:

   ```shell
   gh secret set REPAIR_TOKEN
   ```

## Steps

### 1. Set the flaky test aside

1. Tag the flaky test by adding `[quarantined]` to its name. On Linux or WSL, leave out the `''` after `-i`, here and in
   the next command:

   ```shell
   sed -i '' 's/under 20ms/& [quarantined]/' test/worker.test.mjs && grep -n '^test(' test/worker.test.mjs
   ```

   Two test names print. The second is `"lease window releases under 20ms [quarantined]"`.

2. Change the project's test command to skip that tag:

   ```shell
   sed -i '' 's/node --test/& --test-skip-pattern=quarantined/' package.json && grep '"test"' package.json
   ```

   You should see `"test": "node --test --test-skip-pattern=quarantined test/worker.test.mjs"`.

3. Run the tests. They take a little over five minutes:

   ```shell
   npm test
   ```

   The quarantined test isn't in the list, and the totals include `tests 11`, `pass 11`, and `fail 0`.

### 2. Give the flaky test its own check

Add a `quarantine` job to the end of the checks workflow. It runs only the flaky test, and it shows a warning instead of
failing when the test does:

```shell
cat >> .github/workflows/checks.yml <<'EOF'
  quarantine:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: 22 }
      - run: npm ci
      - id: flaky
        continue-on-error: true
        run: node --test --test-name-pattern=quarantined test/worker.test.mjs
      - if: steps.flaky.outcome == 'failure'
        run: echo "::warning::Quarantined flaky test failed"
EOF
```

It prints nothing.

### 3. Ask Claude Code for the upgrade

1. Push your changes to `main`:

   ```shell
   git commit -am "Quarantine the flaky test"
   git push
   ```

2. File the upgrade issue. Its text comes from `upgrade-request.md`, and its label starts Claude Code:

   ```shell
   gh issue create -l dependency-upgrade -t "Upgrade: winston to 3" -F ../upgrade-request.md
   ```

   You should see the new issue's address.

3. Give Claude Code about 10 minutes, then list the open pull requests. Run this again every minute or so until one
   shows up:

   ```shell
   gh pr list
   ```

   You should see a pull request named something like `Upgrade winston to 3`. Note its number, because the next steps use
   it. If none has shown up after 30 minutes, open your repository's **Actions** tab and read the **Dependency Upgrade**
   run to see where Claude Code stopped.

4. Wait for the pull request's checks, which take about six minutes:

   ```shell
   gh pr checks <pull request number> --watch
   ```

   `lint`, `typecheck`, `unit`, and `quarantine` should all pass.

### 4. See that nothing holds the pull request back

1. Open the pull request in your browser:

   ```shell
   gh pr view <pull request number> --web
   ```

2. Scroll down to **All checks have passed**, and click it if the list of checks is closed. All four checks passed, none
   is marked **Required**, and the **Merge pull request** button is green. You could merge Claude Code's work right now
   with nobody's approval. Don't click it, and leave the page open.

### 5. Name the owner

1. Make yourself the code owner of every file. Put your own username in this command before you run it:

   ```shell
   echo '* @<your GitHub username>' > .github/CODEOWNERS && cat .github/CODEOWNERS
   ```

   You should see `* @` followed by your username.

2. Push the file to `main`:

   ```shell
   git add .github
   git commit -m "Name the code owner"
   git push
   ```

3. Bring that commit into the pull request's branch:

   ```shell
   gh pr update-branch <pull request number>
   ```

4. That starts the checks again. Give them a minute to start, then wait for all four to pass:

   ```shell
   gh pr checks <pull request number> --watch
   ```

### 6. Protect the main branch

Add a rule to `main`. A merge now needs the code owner's approval and passing `lint`, `typecheck`, and `unit` checks. The
`quarantine` check isn't in the list, so the flaky test can't block a merge:

```shell
gh api -X PUT 'repos/{owner}/{repo}/branches/main/protection' --input - --silent <<'EOF' && echo "main is protected"
{
  "required_status_checks": {
    "strict": true,
    "contexts": ["lint", "typecheck", "unit"]
  },
  "required_pull_request_reviews": {
    "required_approving_review_count": 1,
    "require_code_owner_reviews": true,
    "dismiss_stale_reviews": true
  },
  "enforce_admins": true,
  "restrictions": null
}
EOF
```

You should see `main is protected`.

### 7. Look at the pull request again

Go back to the pull request in your browser and reload the page. `lint`, `typecheck`, and `unit` are now marked
**Required**, and `quarantine` isn't. **Merging is blocked** says it's waiting on a code owner review from you, and the
**Merge pull request** button is off. Claude Code's upgrade can't reach `main` until you approve it.

## Clean up

1. Delete the repository. On GitHub, open `dispatch-worker`, go to **Settings**, scroll to **Danger Zone**, and click
   **Delete this repository**. That removes its issues, pull requests, runs, and stored secrets too.
2. Delete the personal access token at <https://github.com/settings/personal-access-tokens>.
3. If you made an API key only for this demo, delete it in the Claude Console. Deleting the repository doesn't cancel it.
4. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, click
   **Configure** next to Claude, and uninstall it.
