# Routing failed check logs

## What this demo shows

You'll send a pull request's failed GitHub Actions check logs to Claude Code automatically and read a diagnosis in a pull request comment.

## What you need

- Visual Studio Code (with the integrated terminal panel) and Google Chrome
- Git 2.31 or later and [GitHub CLI](https://cli.github.com/) (`gh`) 2.0 or later
- A GitHub account. Standard GitHub-hosted runners are free for public repositories, and anyone can read a public repository's logs.
- An Anthropic Console account with API credit and an Anthropic API key. Anthropic charges for the input and output tokens used by the two Claude Code runs with Claude Sonnet 5.6. [GitHub Actions billing](https://docs.github.com/en/actions/concepts/billing-and-usage) · [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing)

GitHub Actions installs pytest and runs the tests on Python 3.12, so you don't need Python on your computer. On Windows, run the shell commands below in Windows Subsystem for Linux (WSL).

## Set up

The `files` folder holds two snapshots of the project: `files/parcel-api` is the `main` branch (with both starter workflows under `.github/workflows/`), and `files/parcel-api-add-oversize-surcharge` is the failing pull request branch.

1. Copy `files/parcel-api` to a folder you can edit, making sure the hidden `.github` folder comes with the copy. Open the new `parcel-api` folder in Visual Studio Code and open the integrated terminal panel there.

   ```sh
   cp -R files/parcel-api parcel-api
   ```

   ```sh
   cd parcel-api
   ```

2. Start the Git repository on `main` and commit the starter files. Set your Git `user.name` and `user.email` first if Git asks for a name and email.

   ```sh
   git init --initial-branch main
   ```

   ```sh
   git add .
   ```

   ```sh
   git commit -m "Initial parcel-api service"
   ```

3. Sign in to GitHub CLI over HTTPS with the `workflow` scope so GitHub CLI can push workflow files, and choose Yes when prompted to authenticate Git. Then create a public `parcel-api` repository under your GitHub account just for this exercise.

   ```sh
   gh auth login --hostname github.com --git-protocol https --scopes workflow
   ```

   ```sh
   gh repo create parcel-api --public --source=. --remote=origin
   ```

4. Configure the new repository on GitHub:
   - Under **Settings → Actions → General**, allow GitHub Actions to run the actions used in the workflows and select **Require approval for all external contributors**.
   - Open [github.com/apps/claude](https://github.com/apps/claude) and install the Claude GitHub App on your account for `parcel-api` only. (If the app is already installed, choose **Configure** and add `parcel-api`.)
   - Under **Settings → Secrets and variables → Actions**, add a repository secret named `ANTHROPIC_API_KEY` with `<your Anthropic API key>` as the value. [GitHub Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository) · [Claude Code setup](https://github.com/anthropics/claude-code-action/blob/main/docs/setup.md)

5. Push `main`. Wait for the **CI** run on `main` to pass, then create the `add-oversize-surcharge` branch, copy in the branch snapshot, and push the branch.

   ```sh
   git push -u origin main
   ```

   ```sh
   git switch --create add-oversize-surcharge
   ```

   ```sh
   cp -R ../files/parcel-api-add-oversize-surcharge/. .
   ```

   ```sh
   git add .
   ```

   ```sh
   git commit -m "Add oversize surcharge to parcel quotes"
   ```

   ```sh
   git push -u origin add-oversize-surcharge
   ```

6. Open pull request #1 into `main` and switch back to `main` locally. On GitHub, wait for **Unit tests** and **Integration tests** to fail on pull request #1. The **Conversation** tab should show `0` comments.

   ```sh
   gh pr create --base main --head add-oversize-surcharge --title "Add oversize surcharge to parcel quotes" --body "Parcels over 20 kg now pay a 9.00 oversize surcharge, and labels flag oversize parcels."
   ```

   ```sh
   git switch main
   ```

## Steps

1. In Google Chrome, open pull request #1 (`Add oversize surcharge to parcel quotes`) on the **Conversation** tab. Confirm pull request #1 is **Open** and shows `0` comments. Then open pull request #1's **CI** run and confirm the status is **Failure** with both **Unit tests** and **Integration tests** failed.

2. In Visual Studio Code, create `.github/workflows/ci-feedback.yml` on `main`, paste the workflow below, and save the file. This first version leaves off any `if:` condition so you can watch a passing run start **CI Feedback**. Keep **Require approval for all external contributors** turned on in **Settings → Actions → General** so only your own pushes run CI until step 5 adds the repository filter. (If you type the YAML line by line in Visual Studio Code, check each line's leading spaces because the built-in YAML settings auto-indent on Return.) [GitHub Actions workflow triggers](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_run)

   ```yaml
   name: CI Feedback

   on:
     workflow_run:
       workflows: ["CI"]
       types: [completed]

   permissions:
     actions: read
     contents: read
     pull-requests: write
     id-token: write

   jobs:
     diagnose:
       runs-on: ubuntu-latest
       env:
         PR: ${{ github.event.workflow_run.pull_requests[0].number }}
       steps:
         - name: Check out the branch CI tested
           uses: actions/checkout@v6
           with:
             ref: ${{ github.event.workflow_run.head_branch }}

         - name: Get failed logs
           id: logs
           env:
             RUN_ID: ${{ github.event.workflow_run.id }}
             GH_TOKEN: ${{ github.token }}
           run: |
             {
               echo 'errors<<EOF'
               gh run view "$RUN_ID" --log-failed | tail -n 150
               echo 'EOF'
             } >> "$GITHUB_OUTPUT"

         - name: Diagnose the failure
           id: diagnose
           uses: anthropics/claude-code-action@v1
           with:
             anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
             prompt: |
               CI failed on pull request #${{ env.PR }}.
               Run: ${{ github.event.workflow_run.html_url }}
               If the logs are empty, say so in diagnosis.
               Failed step logs:
               ${{ steps.logs.outputs.errors }}
               Name each failing check and explain what broke it.
             claude_args: |
               --model claude-sonnet-5-6 --max-turns 25
               --tools Read,Grep,Glob
               --json-schema '{"type":"object",
                 "properties":{"diagnosis":{"type":"string"}},
                 "required":["diagnosis"]}'

         - name: Comment on the pull request
           env:
             GH_TOKEN: ${{ github.token }}
             RESULT: ${{ steps.diagnose.outputs.structured_output }}
           run: gh pr comment "$PR" --body "$(jq -r .diagnosis <<< "$RESULT")"
   ```

3. In the integrated terminal panel in Visual Studio Code, commit and push the workflow to `main`:

   ```sh
   git add . && git commit -m "Add feedback workflow" && git push
   ```

   The output should end with `main -> main`.

4. On GitHub, open the **Actions** tab and wait for the list to update (GitHub auto-refreshes every 30 seconds). **CI** passes on `Add feedback workflow`, and **CI Feedback #1** appears above that run and finishes with a red X (**Failure**). Click **CI Feedback #1**, click `diagnose` in the left column, and scroll down the job log: **Diagnose the failure** has a green check, while **Comment on the pull request** has a red X reading `no pull requests found for branch "main"`. Click **Diagnose the failure** and click `Run anthropics/claude-code-action@v1` on line 1 to expand the input. You should see `prompt: CI failed on pull request #.` with no number after `#`, and a blank line below `Failed step logs:` before the instruction to name each failing check.

5. Return to `.github/workflows/ci-feedback.yml` in Visual Studio Code and insert the condition below on its own lines right above `runs-on: ubuntu-latest` (line 16, column 1), keeping 4 spaces before `if:` and 6 spaces before the four lines under `if:`. In Visual Studio Code, press `Control-G`, enter `16`, press Return, and press `Command-Left` twice on macOS (or `Home` twice on Linux or Windows) to reach column 1. Save the file.

   ```yaml
       if: >-
         github.event.workflow_run.conclusion == 'failure' &&
         github.event.workflow_run.pull_requests[0] &&
         github.event.workflow_run.head_repository.id ==
         github.event.repository.id
   ```

6. In the integrated terminal panel in Visual Studio Code, commit and push the updated workflow to `main`:

   ```sh
   git commit -am "Run only for failed pull requests" && git push
   ```

   The output should end with `main -> main`.

7. On GitHub, open the **Actions** tab and wait for the new runs. **CI** passes on `Run only for failed pull requests`, and **CI Feedback #2** sits above that passing run with a gray slashed circle (skipped).

8. Return to pull request #1's failed **CI** run, choose **Re-run jobs → Re-run failed jobs**, and click **Re-run jobs** in the dialog. Status reads **Queued** and then turns to **Failure**, with both **Unit tests** and **Integration tests** failing again. [Re-running jobs on GitHub](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs#re-running-failed-jobs)

9. Open the **Actions** tab and wait for **CI Feedback #3** at the top of the list to finish with a green check above the skipped **CI Feedback #2**.

10. Open pull request #1's **Conversation** tab. Under the pull request's commit, a comment from `github-actions` names both failed checks and their causes (the exact wording changes between runs): **Unit tests** fails because `tests/test_rates.py` uses `Decimal` without importing `Decimal`, and **Integration tests** fails because `tests/integration/test_label_flow.py` reads `tracking_id` while `parcel_api/labels.py` returns `tracking_number`.

## Clean up

1. Delete `<your GitHub username>/parcel-api` under **Settings → General → Danger Zone**. Deleting the repository removes the pull request, workflow runs, and `ANTHROPIC_API_KEY` secret. [Deleting a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/deleting-a-repository)
2. If you installed the Claude GitHub App only for this exercise, open [github.com/settings/installations](https://github.com/settings/installations), click **Configure** next to Claude, and uninstall the app (or remove `parcel-api` from the app's repository access).
3. If you created an Anthropic API key only for this exercise, revoke the key in the Claude Console.
