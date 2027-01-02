# Stopping failed repairs for a reviewer

## What this demo shows

You'll change a GitHub Actions workflow so that Claude Code, Anthropic's coding agent, stops repairing a pull request that no
code edit can fix. The workflow then hands the pull request to a reviewer, with Claude Code's reason and links to the repair
runs.

## What you need

- A macOS or Linux terminal. On Windows, use Windows Subsystem for Linux (WSL).
- Git 2.31 or later, with your name and email set
- GitHub CLI (`gh`) 2.40 or later
- Visual Studio Code or another text editor, and a web browser
- A GitHub account. A free account works. The repository you'll make is public, so its workflow runs are free, but anyone can
  read its logs.
- A Claude Console account with API credit, and an API key from <https://platform.claude.com>. Anthropic charges for the
  tokens Claude Code uses. Expect Claude Code to run about four times: twice while you set up and twice in the steps.

You don't need Python. The tests run on GitHub, not on your computer.

## Set up

The demo starts with a pull request that Claude Code already failed to repair, so you'll make your own repository and let
Claude Code fail there first. The `files` folder holds:

- `files/parcel-api`: the project's `main` branch
- `files/parcel-api-sign-delivery-webhooks`: the pull request's branch

### 1. Put the project on GitHub

1. Copy the whole `files` folder to a place you can edit, including the hidden `.github` folders inside. Open a terminal in
   the `parcel-api` folder of your copy. Run every command on this page in that one terminal window.

2. Sign in to GitHub. Choose `GitHub.com` and `HTTPS`, and say yes when GitHub CLI asks to authenticate Git. The `workflow`
   scope lets you push workflow files:

   ```shell
   gh auth login --scopes workflow
   ```

3. Commit the files, then create the repository and push the commit:

   ```shell
   git init -b main
   git add --all
   git commit -m "parcel-api with the repair workflow"
   gh repo create parcel-api-stuck-repairs --public --source . --push
   ```

### 2. Add the settings the workflow uses

1. Open <https://github.com/apps/claude> and install the Claude GitHub App on your account. Choose **Only select
   repositories** and pick `parcel-api-stuck-repairs`. If you already have the app, click **Configure** and add
   `parcel-api-stuck-repairs`.

2. Save your Claude API key as a repository secret. Paste the key when the command asks:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

3. Open <https://github.com/settings/personal-access-tokens/new> and make a fine-grained personal access token. Under
   **Repository access**, choose **Only select repositories** and pick `parcel-api-stuck-repairs`. Under the repository
   permissions, set **Contents** to **Read and write**.

4. Save the token as the second secret. The workflow pushes Claude Code's fixes with `REPAIR_TOKEN`:

   ```shell
   gh secret set REPAIR_TOKEN
   ```

   Don't add a `WEBHOOK_SIGNING_SECRET` secret. The demo needs that secret to be missing.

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

7. Let GitHub Actions open pull requests. Type `{owner}` and `{repo}` exactly as shown, because GitHub CLI fills in both
   values:

   ```shell
   gh api --method PUT "repos/{owner}/{repo}/actions/permissions/workflow" -f default_workflow_permissions=write -F can_approve_pull_request_reviews=true
   ```

8. Create and close 14 placeholder issues. GitHub numbers issues and pull requests together, so your pull request will be
   #15, the number the demo's commands use:

   ```shell
   for n in $(seq 1 14); do
     gh issue create --title "Seed issue $n" --body "Placeholder"
     gh issue close "$n"
     sleep 1
   done
   ```

### 3. Open the pull request

GitHub won't let you review a pull request you opened, so a temporary workflow opens the pull request for you.

1. Make the pull request's branch, add the new code and its tests, and push:

   ```shell
   git switch --create sign-delivery-webhooks
   cp ../parcel-api-sign-delivery-webhooks/src/parcel/webhooks.py src/parcel/
   cp ../parcel-api-sign-delivery-webhooks/tests/test_webhooks.py tests/
   git add --all
   git commit -m "Sign delivery webhooks"
   git push --set-upstream origin sign-delivery-webhooks
   ```

2. Go back to `main`:

   ```shell
   git switch main
   ```

3. Save this temporary workflow as `.github/workflows/open-pr.yml`:

   ```yaml
   name: Open PR Helper

   on:
     workflow_dispatch:
       inputs:
         head: {required: true}
         title: {required: true}
         body: {required: true}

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
             HEAD: ${{ inputs.head }}
             TITLE: ${{ inputs.title }}
             BODY: ${{ inputs.body }}
           run: gh pr create --head "$HEAD" --base main --title "$TITLE" --body "$BODY"
   ```

4. Push the temporary workflow:

   ```shell
   git add --all
   git commit -m "Temporary pull request opener"
   git push
   ```

5. Start the temporary workflow. If GitHub says the workflow can't be found, wait a few seconds and try again:

   ```shell
   gh workflow run open-pr.yml -f head=sign-delivery-webhooks -f title="Sign delivery webhooks" -f body="Signs each delivery webhook so receivers can check who sent it."
   ```

6. After about 30 seconds, check for the pull request:

   ```shell
   gh pr list
   ```

   You should see #15, `Sign delivery webhooks`.

7. Remove the temporary workflow:

   ```shell
   git rm .github/workflows/open-pr.yml
   git commit -m "Remove the temporary pull request opener"
   git push
   ```

### 4. Let Claude Code run out of attempts

1. Push a README change to the pull request's branch, which starts the `CI` workflow:

   ```shell
   git switch sign-delivery-webhooks
   cp ../parcel-api-sign-delivery-webhooks/README.md README.md
   git commit -am "Document webhook signing"
   git push
   ```

2. Wait a few minutes, then list the repair runs:

   ```shell
   gh run list --workflow claude-repair.yml
   ```

   Run the command again until two runs named `Claude Repair for #15` are completed. The first run adds a missing import. The
   second run finds nothing in the code to fix.

3. Find the ID of the newest `CI` run, which failed:

   ```shell
   gh run list --workflow ci.yml --limit 1
   ```

4. Paste this function into your terminal. The function adds the `rerun-repair` command you'll use in the steps:

   ```shell
   rerun-repair() {
     local ci="$1" previous candidate attempt
     previous=$(gh run list -w claude-repair.yml -L 1 --json databaseId --jq '.[0].databaseId') || return 1
     gh run rerun "$ci" --failed || return 1
     gh run watch "$ci" >/dev/null || return 1
     for attempt in {1..36}; do
       candidate=$(gh run list -w claude-repair.yml -L 1 --json databaseId,displayTitle --jq '.[] | select(.displayTitle == "Claude Repair for #15") | .databaseId') || return 1
       if [[ -n "$candidate" && "$candidate" != "$previous" ]]; then
         gh run watch "$candidate" >/dev/null || return 1
         REPAIR="$candidate"
         echo "CI $ci: $(gh run view "$ci" --json conclusion --jq .conclusion)"
         echo "Claude Repair $REPAIR: $(gh run view "$REPAIR" --json conclusion --jq .conclusion)"
         return
       fi
       sleep 5
     done
     echo "No new Claude Repair run for #15" >&2
     return 1
   }
   ```

5. Use `rerun-repair` on the failed `CI` run:

   ```shell
   rerun-repair <CI run ID>
   ```

   `rerun-repair` retries the failed `CI` job, waits for the `Claude Repair` run that follows, and saves the repair run's ID in
   `$REPAIR`. Expect a wait of a minute or two each time.

6. Check the pull request's labels:

   ```shell
   gh pr view 15 --json labels --jq '.labels[].name'
   ```

   You should see `repair-attempt-1`, `repair-attempt-2`, and `repair-limit-reached`.

7. Go back to `main` and fetch Claude Code's commit:

   ```shell
   git switch main
   git fetch
   ```

Claude Code doesn't answer the same way every time. If the first repair run didn't push the import fix, or the `CI` run
passes, delete the repository and start again.

## Steps

### Find out why the repairs failed

1. List the four newest runs:

   ```shell
   gh run list --limit 4 --json databaseId,displayTitle,conclusion --jq '.[] | "\(.databaseId)  \(.conclusion)  \(.displayTitle)"'
   ```

   From the top, you should see the repair run that stopped at the limit, the second repair attempt, the failed `CI` run
   (`failure  Sign delivery webhooks`), and the first repair attempt. Each row starts with the run's ID.

2. Read the first attempt's log, using the ID in the bottom row:

   ```shell
   gh run view <first attempt ID> --log | grep -E "used on #15|file changed|to push.$"
   ```

   You should see `Repair attempts used on #15: 0 of 2` and `1 file changed, 1 insertion(+)`.

3. See what Claude Code changed:

   ```shell
   git show --oneline origin/sign-delivery-webhooks
   ```

   The commit `Repair attempt for #15` adds one line, `+import hashlib`. Remember the short commit ID beside the message.

4. Read the second attempt's log, using the ID in the second row:

   ```shell
   gh run view <second attempt ID> --log | grep -E "used on #15|file changed|to push.$"
   ```

   You should see `Repair attempts used on #15: 1 of 2` and `Claude Code changed nothing under src/. No fix to push.`

5. Read the failed test's error, using the ID beside `failure`:

   ```shell
   CI=<CI run ID>; gh run view "$CI" --log-failed | grep FAILED
   ```

   One test failed with `RuntimeError: WEBHOOK_SIGNING_SECRET is not set`. Later steps reuse `$CI`, so stay in the same
   terminal window.

6. Check whether the test step passes the secret:

   ```shell
   grep -A 3 "Run pytest" .github/workflows/ci.yml
   ```

   You should see `WEBHOOK_SIGNING_SECRET: ${{ secrets.WEBHOOK_SIGNING_SECRET }}` under `env:`.

7. List the repository's secret names:

   ```shell
   gh secret list --app actions --json name --jq '.[].name'
   ```

   You should see only `ANTHROPIC_API_KEY` and `REPAIR_TOKEN`. The signing secret is missing, and no code edit can add a
   repository secret.

### Stop the repair with a label

8. Open `.github/workflows/claude-repair.yml` in your editor. In the `Count repair attempts` step, paste this check right
   above the line that starts with `n=$(gh pr view`. Keep the spaces at the start of each line, here and in later steps:

   ```yaml
             if gh pr view "$PR" --json labels --jq '.labels[].name' |
                 grep -qx needs-human; then
               echo "#$PR needs a person. No repair this time."
               exit 0
             fi
   ```

9. Save the file, then commit and push:

   ```shell
   git commit -am "Stop repairs when a person is needed" && git push
   ```

   You should see `main -> main` at the end.

10. Add the label to the pull request:

    ```shell
    gh issue edit 15 --add-label needs-human
    ```

    The command prints the link to pull request #15.

11. Rerun the failed `CI` job:

    ```shell
    rerun-repair "$CI"
    ```

    The last line shows the new `Claude Repair` run's ID and `success`.

12. Check whether Claude Code ran:

    ```shell
    gh run view "$REPAIR" --verbose | grep -F 'Repair with Claude Code'
    ```

    The dash beside `Repair with Claude Code` means GitHub skipped the step.

13. Find out why GitHub skipped the step:

    ```shell
    gh run view "$REPAIR" --log | grep -F '#15 needs a person'
    ```

    You should see `#15 needs a person. No repair this time.`

### Let Claude Code ask for help

14. Clear the labels so Claude Code can run again:

    ```shell
    gh issue edit 15 --remove-label needs-human,repair-attempt-1,repair-attempt-2,repair-limit-reached
    ```

    The command prints the link to pull request #15 again.

15. In `claude-repair.yml`, select the whole `Repair with Claude Code` step, from its `- name:` line through its
    `claude_args:` line. Paste these two steps over the selection, and leave the blank line above `- name: Push the fix`:

    ```yaml
          - name: Repair with Claude Code
            id: claude
            if: steps.gate.outputs.should_repair == 'true'
            uses: anthropics/claude-code-action@v1
            with:
              anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
              prompt: |
                CI failed on pull request #${{ env.PR }}. The failed step logs are in failed.log.
                Fix the cause in the application code under src/.
                Rules:
                - Never change, remove, or skip a test or an assertion under tests/.
                - Never edit a file the failure does not involve.
                - If failed.log shows that a missing secret or setting
                  blocks the fix, set needs_human to true.
                  Leave the source files unchanged in that case.
              claude_args: |
                --max-turns 10 --tools "Read,Edit,Glob,Grep"
                --allowedTools "Read,Edit,Glob,Grep"
                --json-schema '{"type":"object",
                  "required":["needs_human","reason"],
                  "properties":{"needs_human":{"type":"boolean"},
                    "reason":{"type":"string"}}}'

          - name: Report Claude's answer
            if: steps.claude.outputs.structured_output != ''
            env:
              ANSWER: ${{ steps.claude.outputs.structured_output }}
            run: |
              jq -cr '"Claude answer: " + ({needs_human, reason} | tojson)' <<< "$ANSWER"
    ```

    The prompt tells Claude Code when to ask for help, the JSON schema requires a yes-or-no answer and a reason, and the
    `Report Claude's answer` step logs both.

16. Save the file, then commit and push:

    ```shell
    git commit -am "Ask for help when settings block a repair" && git push
    ```

    You should see `main -> main` at the end.

17. Rerun the failed `CI` job:

    ```shell
    rerun-repair "$CI"
    ```

    The last line shows a new repair run ID and `success`.

18. Read Claude Code's answer:

    ```shell
    gh run view "$REPAIR" --log | sed -n 's/^.*Claude answer: {/{/p' | fold -s -w 68
    ```

    You should see `"needs_human":true` and a reason that names `WEBHOOK_SIGNING_SECRET`. Claude Code words the reason
    differently on each run. If the answer is `false`, repeat steps 14, 17, and 18.

### Hand off to a reviewer

19. At the end of `claude-repair.yml`, below the `git push` line, leave one blank line and paste these two steps:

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
                --json databaseId,displayTitle,conclusion,url \
                --jq '.[] | select(.conclusion != "skipped")
                  | select(.displayTitle == "Claude Repair for #'$PR'")
                  | "- [Run " + (.databaseId|tostring) + "](" + .url + ")"')
              gh pr comment "$PR" \
                --body "Claude Code stopped repairing #$PR: $reason

              Repair runs:
              $runs

              Claude's log: ${LOG_URL:-not uploaded}"
              gh pr edit "$PR" --add-reviewer "$REVIEWER"
    ```

    The first step uploads Claude Code's log. The second step adds the label, posts a comment, and requests your reviewer when
    Claude Code asks for help or the attempts run out.

20. Save the file, then commit and push:

    ```shell
    git commit -am "Hand stalled repairs to a reviewer" && git push
    ```

    You should see `main -> main` at the end.

21. Rerun the failed `CI` job:

    ```shell
    rerun-repair "$CI"
    ```

    The last line shows a new repair run ID and `success`.

22. Find the link to the workflow's comment:

    ```shell
    gh run view "$REPAIR" --log | grep -oE 'https://[^ ]+#issuecomment-[0-9]+'
    ```

    You should see a link that ends in `#issuecomment-` and a number. If no link appears, Claude Code answered `false`, so
    clear the labels with the command in step 14, then repeat steps 21 and 22.

23. Open the link in your browser. The comment gives Claude Code's reason, lists the repair runs under `Repair runs:`, and
    ends with a `Claude's log:` link. At the top of the pull request's page, you're listed under **Reviewers** and
    `needs-human` is under **Labels**.

### Find the earlier fix

24. Check that the pull request is still open:

    ```shell
    gh pr list
    ```

    You should see #15, `Sign delivery webhooks`.

25. Check out the pull request's branch, the way a reviewer would:

    ```shell
    gh pr checkout 15 && git log -n 3 --oneline
    ```

    The top commit is `Repair attempt for #15`, with the short commit ID from step 3, so your reviewer still has the import
    fix.

## Clean up

1. Delete the repository, along with its issues, pull request, workflow runs, and secrets. The first command lets GitHub CLI
   delete repositories:

   ```shell
   gh auth refresh --scopes delete_repo
   gh repo delete <your GitHub username>/parcel-api-stuck-repairs
   ```

   Type the repository name when GitHub CLI asks you to confirm.

2. Delete the personal access token at <https://github.com/settings/personal-access-tokens>.
3. If you made an API key only for this demo, delete the key in the Claude Console.
4. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, click
   **Configure** next to Claude, and uninstall the app.
