# Stopping failed repairs for a reviewer

## What this demo shows

You'll change a GitHub Actions workflow to stop asking Claude Code, Anthropic's coding agent, to repair a pull request
that no code edit can fix. The workflow then hands the pull request to a reviewer, with the reason and links to every repair
run.

## What you need

- A macOS or Linux terminal. On Windows, use Windows Subsystem for Linux (WSL).
- Git 2.31 or later, with your name and email set
- GitHub CLI (`gh`) 2.40 or later
- A web browser and a text editor
- A GitHub account. A free account works. The repository you'll make is public, so its workflow runs are free, but anyone can
  read its logs.
- A Claude Console account with API credit, and an API key from <https://platform.claude.com>. Anthropic charges for the
  tokens Claude Code uses. Claude Code runs about three times here, twice while you set up and once in the steps.

You don't need Python. The tests run on GitHub, not on your computer.

## Set up

This demo starts on GitHub, with a pull request that Claude Code already failed to repair. You'll make your own repository
and let Claude Code fail there first.

The `files` folder holds two versions of the project. `files/parcel-api` is the `main` branch, and
`files/parcel-api-sign-delivery-webhooks` is the pull request's branch.

### 1. Put the project on GitHub

1. Copy the `files/parcel-api` folder to a place you can edit. Make sure the hidden `.github` folder comes with it. Open a
   terminal in your copy, and run every command on this page there.

2. Sign in to GitHub. Choose `GitHub.com` and `HTTPS`, and say yes when GitHub CLI asks to authenticate Git. The `workflow`
   scope lets you push workflow files:

   ```shell
   gh auth login --scopes workflow
   ```

3. Commit the files, then create the repository and push to it:

   ```shell
   git init -b main
   git add --all
   git commit -m "parcel-api with the repair workflow"
   gh repo create parcel-api-stuck-repairs --public --source . --push
   ```

### 2. Add the settings the workflow uses

1. Open <https://github.com/apps/claude> and install the Claude GitHub App on your account. Choose **Only select
   repositories** and pick `parcel-api-stuck-repairs`. If you already have the app, click **Configure** and make sure the app
   covers `parcel-api-stuck-repairs`.

2. Save your Claude API key as a repository secret. Paste the key when the command asks for it:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

3. Open <https://github.com/settings/personal-access-tokens/new> and make a fine-grained personal access token. Under
   **Repository access**, choose **Only select repositories** and pick `parcel-api-stuck-repairs`. Under the repository
   permissions, set **Contents** to **Read and write**.

4. Save that token as the second secret, and paste the token when asked. The workflow pushes Claude Code's fixes with
   `REPAIR_TOKEN`:

   ```shell
   gh secret set REPAIR_TOKEN
   ```

   Don't add a `WEBHOOK_SIGNING_SECRET` secret. The demo needs `WEBHOOK_SIGNING_SECRET` to be missing.

5. Make yourself the reviewer who takes over:

   ```shell
   gh variable set ESCALATION_REVIEWER --body "<your GitHub username>"
   ```

6. Create the four labels:

   ```shell
   gh label create repair-attempt-1 --color fbca04
   gh label create repair-attempt-2 --color d93f0b
   gh label create repair-limit-reached --color b60205
   gh label create needs-human --color 5319e7
   ```

7. Let GitHub Actions open pull requests. Type `{owner}` and `{repo}` exactly as shown, because the GitHub CLI fills those
   placeholders in:

   ```shell
   gh api --method PUT "repos/{owner}/{repo}/actions/permissions/workflow" -f default_workflow_permissions=write -F can_approve_pull_request_reviews=true
   ```

### 3. Open the pull request

GitHub won't let you be the reviewer on a pull request you opened, so a short, temporary workflow opens the pull request for
you.

1. Make the branch:

   ```shell
   git switch --create sign-delivery-webhooks
   ```

2. From `files/parcel-api-sign-delivery-webhooks`, copy `src/parcel/webhooks.py` and `tests/test_webhooks.py` to the same
   paths in your copy. Leave `README.md` for later. Commit and push:

   ```shell
   git add --all
   git commit -m "Sign delivery webhooks"
   git push --set-upstream origin sign-delivery-webhooks
   ```

3. Go back to `main`:

   ```shell
   git switch main
   ```

4. Save this workflow as `.github/workflows/open-pr.yml`:

   ```yaml
   name: Open pull request

   on: workflow_dispatch

   permissions:
     contents: read
     pull-requests: write

   jobs:
     open:
       runs-on: ubuntu-latest
       steps:
         - env:
             GH_TOKEN: ${{ github.token }}
             GH_REPO: ${{ github.repository }}
           run: >-
             gh pr create --base main --head sign-delivery-webhooks
             --title "Sign delivery webhooks"
             --body "Signs each delivery webhook so receivers can check who sent it."
   ```

5. Push the temporary workflow:

   ```shell
   git add --all
   git commit -m "Temporary pull request opener"
   git push
   ```

6. Start the workflow. If GitHub says it can't find the workflow, wait a few seconds and try again:

   ```shell
   gh workflow run open-pr.yml
   ```

7. After about 30 seconds, check for the pull request:

   ```shell
   gh pr list
   ```

   You should see #1, `Sign delivery webhooks`. In the video the pull request is #15, because the video's repository had
   earlier issues and pull requests.

8. Remove the temporary workflow:

   ```shell
   git rm .github/workflows/open-pr.yml
   git commit -m "Remove the temporary pull request opener"
   git push
   ```

### 4. Let Claude Code run out of attempts

1. Switch to the pull request's branch:

   ```shell
   git switch sign-delivery-webhooks
   ```

2. Replace `README.md` with the one from `files/parcel-api-sign-delivery-webhooks`. Then push `README.md`, which starts the
   checks:

   ```shell
   git commit -am "Document webhook signing"
   git push
   ```

3. Wait a few minutes, then list the repair runs:

   ```shell
   gh run list --workflow claude-repair.yml
   ```

   Run the command again until two runs named `Claude Repair for #1` are completed. The first adds a missing import. The
   second finds nothing in the code to fix.

4. Find the ID of the newest `CI` run, which failed:

   ```shell
   gh run list --workflow ci.yml --limit 1
   ```

5. Re-run that failed `CI` run, with its ID in place of `<CI run ID>`:

   ```shell
   gh run rerun <CI run ID> --failed
   ```

6. After about a minute, check the pull request's labels:

   ```shell
   gh pr view 1 --json labels --jq '.labels[].name'
   ```

   You should see `repair-attempt-1`, `repair-attempt-2`, and `repair-limit-reached`.

7. Go back to `main` and fetch Claude Code's commit:

   ```shell
   git switch main
   git fetch
   ```

Claude Code doesn't answer the same way every time. If `repair-limit-reached` is missing, re-run the newest failed `CI` run
until `repair-limit-reached` shows up. If `CI` passes, Claude Code worked around the missing secret, so delete the
repository and start again.

## Steps

### Find out why the repairs failed

1. List the four newest runs:

   ```shell
   gh run list --limit 4 --json databaseId,displayTitle,conclusion --jq '.[] | "\(.databaseId)  \(.conclusion)  \(.displayTitle)"'
   ```

   Each row shows a run ID, its result, and its title. From the top, you should see the `Claude Repair for #1` run that
   stopped at the limit, the second `Claude Repair for #1` attempt, the failed `CI` run (`Sign delivery webhooks`, with
   `failure`), and the first `Claude Repair for #1` attempt at the bottom. Keep these IDs handy.

2. Read the first attempt's log:

   ```shell
   gh run view <first attempt ID> --log | grep -E "used on #1|file changed|to push.$"
   ```

   You should see `Repair attempts used on #1: 0 of 2` and `1 file changed, 1 insertion(+)`.

3. See what Claude Code changed:

   ```shell
   git show --oneline origin/sign-delivery-webhooks
   ```

   The commit `Repair attempt for #1` shows its short commit ID beside the message and adds one line, `+import hashlib`.

4. Read the second attempt's log:

   ```shell
   gh run view <second attempt ID> --log | grep -E "used on #1|file changed|to push.$"
   ```

   You should see `Repair attempts used on #1: 1 of 2` and `Claude Code changed nothing under src/. No fix to push.`

5. Read the failed check's log:

   ```shell
   gh run view <CI run ID> --log-failed | grep FAILED
   ```

   One test failed with `RuntimeError: WEBHOOK_SIGNING_SECRET is not set`.

6. Check the `Run pytest` step in `.github/workflows/ci.yml` to see where the test reads `WEBHOOK_SIGNING_SECRET` from:

   ```shell
   grep -A 3 "Run pytest" .github/workflows/ci.yml
   ```

   The `Run pytest` step shows `WEBHOOK_SIGNING_SECRET: ${{ secrets.WEBHOOK_SIGNING_SECRET }}` under `env:`, followed by
   `run: pytest -v`.

7. List the repository's Actions secret names:

   ```shell
   gh secret list --app actions --json name --jq '.[].name'
   ```

   Only `ANTHROPIC_API_KEY` and `REPAIR_TOKEN` appear, with no `WEBHOOK_SIGNING_SECRET`. Only secret names appear. Because
   the workflow asks for `WEBHOOK_SIGNING_SECRET` and that secret isn't set, no code edit can fix the failure.

### Add the stop label and the handoff

Open `.github/workflows/claude-repair.yml` in your editor. Keep the spaces at the start of each line you paste.

8. In the `Count repair attempts` step, add this check right above the line that starts with `n=$(gh pr view`:

   ```yaml
             if gh pr view "$PR" --json labels --jq '.labels[].name' |
                 grep -qx needs-human; then
               echo "#$PR needs a person. No repair this time."
               exit 0
             fi
   ```

9. In the `Repair with Claude Code` step, add a step ID right above `uses: anthropics/claude-code-action@v1`:

   ```yaml
           id: claude
   ```

10. In the `Repair with Claude Code` step, replace the `claude_args:` line with these lines. The first two lines finish the
    prompt's list of rules, and the `claude_args:` block makes Claude Code end with a JSON answer:

    ```yaml
                - If failed.log shows that a missing secret or setting
                  blocks the fix, set needs_human to true.
              claude_args: |
                --max-turns 10 --tools "Read,Edit,Glob,Grep"
                --allowedTools "Read,Edit,Glob,Grep"
                --json-schema '{"type":"object",
                  "required":["needs_human","reason"],
                  "properties":{"needs_human":{"type":"boolean"},
                    "reason":{"type":"string"}}}'
    ```

11. Back in `Count repair attempts`, add this line right below `echo "Attempt limit reached. No repair this time."`:

    ```yaml
                echo "should_escalate=true" >> "$GITHUB_OUTPUT"
    ```

12. At the end of the file, below the `git push` line, add a blank line and these two steps. The first step saves Claude
    Code's log, and the second step hands the pull request to your reviewer:

    ```yaml
          - name: Upload Claude's log
            id: upload-trace
            if: always() && steps.claude.outputs.execution_file != ''
            uses: actions/upload-artifact@v4
            with:
              name: claude-log
              path: ${{ steps.claude.outputs.execution_file }}

          - name: Hand off to a person
            if: always()
            env:
              SHOULD_ESCALATE: ${{ steps.gate.outputs.should_escalate }}
              ANSWER: ${{ steps.claude.outputs.structured_output }}
              LOG_URL: ${{ steps.upload-trace.outputs.artifact-url }}
              REVIEWER: ${{ vars.ESCALATION_REVIEWER }}
            run: |
              [ -n "$ANSWER" ] || ANSWER='{}'
              needs_human=$(jq -r '.needs_human // false' <<< "$ANSWER")
              reason=$(jq -r \
                '.reason // "The repair attempt limit was reached."' \
                <<< "$ANSWER")
              if [ "$SHOULD_ESCALATE" != "true" ] &&
                  [ "$needs_human" != "true" ]; then
                exit 0
              fi
              gh pr edit "$PR" --add-label needs-human
              runs=$(gh run list --workflow claude-repair.yml --limit 50 \
                --json displayTitle,conclusion,url \
                --jq '.[] | select(.conclusion != "skipped")
                  | select(.displayTitle == "Claude Repair for #'$PR'")
                  | "- " + .url')
              gh pr comment "$PR" \
                --body "Claude Code stopped repairing #$PR: $reason

              Repair runs:
              $runs

              Claude's log: ${LOG_URL:-not uploaded}"
              gh pr edit "$PR" --add-reviewer "$REVIEWER"
    ```

13. Save the file, then commit and push the change to `main`:

    ```shell
    git commit -am "Hand stuck pull requests to a person" && git push
    ```

    You should see `main -> main` at the end.

### Try the stuck pull request again

14. Clear the labels from the earlier attempts. GitHub treats pull request labels as issue labels, so `gh issue edit` clears
    all three labels even without the `read:org` token scope:

    ```shell
    gh issue edit 1 --remove-label repair-attempt-1,repair-attempt-2,repair-limit-reached
    ```

    The command prints pull request #1's link.

15. Re-run the failed check:

    ```shell
    gh run rerun <CI run ID> --failed
    ```

    You should see `Requested rerun (failed jobs) of run` followed by the run ID.

16. Watch the `CI` run until the `test` job fails again:

    ```shell
    gh run watch <CI run ID>
    ```

    The view updates until the `test` job fails again and your prompt returns. GitHub may print a Node.js 20 notice you can
    ignore.

17. Wait about 15 seconds, then find the new repair run. Repeat this command until the run's status is `completed` (about
    60 to 90 seconds):

    ```shell
    gh run list --workflow claude-repair.yml --limit 1 --json databaseId,status --jq '.[] | "\(.databaseId)  \(.status)"'
    ```

    One row appears with the new repair run's ID first and its status beside the ID.

18. Read Claude Code's answer:

    ```shell
    gh run view <new repair run ID> --log | grep -E "ANSWER: {|to push.$|issuecomment"
    ```

    You should see `Claude Code changed nothing under src/. No fix to push.`, an `ANSWER:` line with `"needs_human":true`
    and a reason that names `WEBHOOK_SIGNING_SECRET`, and a link to the comment the workflow posted. Claude Code's wording
    differs on each run. If Claude Code answered `false` this time, repeat steps 15 to 17. The workflow also hands off when
    a check fails with no attempts left.

19. Open the pull request in your browser:

    ```shell
    gh pr view 1 --web
    ```

    You're listed under **Reviewers**, and `needs-human` is under **Labels**. The comment starts with
    `Claude Code stopped repairing #1:`, gives Claude Code's reason, lists the repair runs, and ends with a link to Claude
    Code's log.

### Check that Claude Code stays out

20. Re-run the failed check once more:

    ```shell
    gh run rerun <CI run ID> --failed
    ```

    You should see `Requested rerun (failed jobs) of run` again.

21. Watch the `CI` run until the `test` job fails again:

    ```shell
    gh run watch <CI run ID>
    ```

    The `test` job fails again and your prompt returns.

22. After about 40 seconds, find the newest repair run:

    ```shell
    gh run list --workflow claude-repair.yml --limit 1 --json databaseId,status --jq '.[] | "\(.databaseId)  \(.status)"'
    ```

    One row appears with a newer repair run ID, already `completed`.

23. Look at the newest repair run's steps:

    ```shell
    gh run view <newest repair run ID> --verbose
    ```

    `Repair with Claude Code` has a dash beside it, so the step was skipped.

24. Find out why the step was skipped:

    ```shell
    gh run view <newest repair run ID> --log | grep "#1 needs a person"
    ```

    You should see `#1 needs a person. No repair this time.`

25. Check that the pull request is still open:

    ```shell
    gh pr list
    ```

    Pull request #1 (`Sign delivery webhooks`) is still open.

26. Check out the pull request's branch, the way a reviewer would:

    ```shell
    gh pr checkout 1 && git log -n 3
    ```

    `Repair attempt for #1` by `github-actions[bot]` is still the newest commit, with the same short commit ID from step 3,
    so your reviewer starts with the `import hashlib` fix already in place.

## Clean up

1. Delete the repository, which also removes its pull request, workflow runs, and secrets. The first command lets the GitHub
   CLI delete repositories:

   ```shell
   gh auth refresh --scopes delete_repo
   gh repo delete <your GitHub username>/parcel-api-stuck-repairs
   ```

   Type the repository name when GitHub CLI asks you to confirm.

2. Delete the personal access token at <https://github.com/settings/personal-access-tokens>.
3. If you made an API key only for this demo, delete the key in the Claude Console.
4. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, click
   **Configure** next to Claude, and uninstall the app.
