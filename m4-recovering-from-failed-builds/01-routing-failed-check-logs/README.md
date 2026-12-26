# Routing failed check logs

## What this demo shows

Send a pull request’s failed GitHub Actions logs to Claude Code and read its diagnosis in a pull request comment.

## What you need

- Git 2.31 or later, [GitHub CLI](https://cli.github.com/) 2.6 or later, Google Chrome and a text editor. GitHub Actions runs pytest on Python 3.12.
- A GitHub account and a billable Anthropic API account with an API key. Standard GitHub-hosted runners are free for public repositories. Anthropic bills for the input and output tokens used by the two Claude Code runs with Claude Sonnet 5.6. [GitHub Actions billing](https://docs.github.com/en/actions/concepts/billing-and-usage) · [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing)

## Set up

1. From the downloaded folder, copy the main snapshot and open the copy. Keep the branch snapshot in `files/parcel-api-add-oversize-surcharge`. The copy includes both starter workflows under `.github/workflows/`.

   ~~~sh
   cp -R files/parcel-api parcel-api
   ~~~

   ~~~sh
   cd parcel-api
   ~~~

2. Initialize `main` and commit the starter files. Use your own Git name and email if Git asks for them.

   ~~~sh
   git init -b main
   ~~~

   ~~~sh
   git add .
   ~~~

   ~~~sh
   git commit -m "Initial parcel-api service"
   ~~~

3. Sign in to GitHub CLI over HTTPS and allow it to push workflow files. Create a new public `parcel-api` repository under your own account just for this exercise.

   ~~~sh
   gh auth login --hostname github.com --git-protocol https --scopes workflow
   ~~~

   ~~~sh
   gh auth setup-git --hostname github.com
   ~~~

   ~~~sh
   gh repo create parcel-api --public --source=. --remote=origin
   ~~~

4. In the new repository’s **Settings → Actions → General**, allow the actions used here and select **Require approval for all external contributors**. Run the exercise on the branch you push to your practice repository. Install the [Claude GitHub App](https://github.com/apps/claude) for this repository only. In **Settings → Secrets and variables → Actions**, add a repository secret named `ANTHROPIC_API_KEY` with your API key as its value. [GitHub Actions settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository) · [Claude Code setup](https://github.com/anthropics/claude-code-action/blob/main/docs/setup.md)

5. Push `main`. Its **CI** run should pass. Then copy in the branch snapshot on a new branch and push it.

   ~~~sh
   git push -u origin main
   ~~~

   ~~~sh
   git switch -c add-oversize-surcharge
   ~~~

   ~~~sh
   cp -R ../files/parcel-api-add-oversize-surcharge/. .
   ~~~

   ~~~sh
   git add .
   ~~~

   ~~~sh
   git commit -m "Add oversize surcharge to parcel quotes"
   ~~~

   ~~~sh
   git push -u origin add-oversize-surcharge
   ~~~

6. Open a pull request into `main` and switch back to `main` locally. On GitHub, wait for **Unit tests** and **Integration tests** to fail on the pull request. Its **Conversation** tab should have no comments.

   ~~~sh
   gh pr create --base main --head add-oversize-surcharge --title "Add oversize surcharge to parcel quotes" --body "Parcels over 20 kg now pay a 9.00 oversize surcharge, and labels flag oversize parcels."
   ~~~

   ~~~sh
   git switch main
   ~~~

## Steps

1. Open the failed CI run from the pull request’s **Checks** tab and confirm both jobs failed.
2. Create `.github/workflows/ci-feedback.yml` on `main`. This version starts when CI finishes and only runs the diagnosis job for branches in your practice repository. The job sends the last 150 lines of failed step logs to Claude Code and posts the diagnosis. [GitHub Actions workflow triggers](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_run)

   ~~~yaml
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
       if: github.event.workflow_run.head_repository.id == github.event.repository.id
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
   ~~~

3. Commit and push. In **Actions**, CI passes on `main`, but **CI Feedback** still starts. Open its `diagnose` job. The comment step fails because there’s no pull request for `main`, and the Claude Code step’s prompt has no pull request number or failed logs.

   ~~~sh
   git add .github/workflows/ci-feedback.yml
   ~~~

   ~~~sh
   git commit -m "Add feedback workflow"
   ~~~

   ~~~sh
   git push
   ~~~

4. Replace the `if` line under `diagnose:` with the condition below. The job still checks that the branch is in your repository and now also requires a failed CI run on a pull request.

   ~~~yaml
       if: >-
         github.event.workflow_run.conclusion == 'failure' &&
         github.event.workflow_run.pull_requests[0] &&
         github.event.workflow_run.head_repository.id ==
         github.event.repository.id
   ~~~

   Commit and push. CI passes and the new **CI Feedback** job is skipped.

   ~~~sh
   git commit -am "Run only for failed pull requests"
   ~~~

   ~~~sh
   git push
   ~~~

5. Return to the pull request’s failed CI run and choose **Re-run jobs → Re-run failed jobs**, then confirm. Both jobs fail again, **CI Feedback** succeeds, and a new pull request comment explains both errors. Unit tests use `Decimal` without importing it. Integration tests expect `tracking_id`, but the code returns `tracking_number`. [Re-running jobs on GitHub](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs#re-running-failed-jobs)

## Clean up

Delete the practice repository under **Settings → General → Danger Zone**. This removes its pull request, workflow runs and repository secret. Remove the Claude GitHub App installation if you installed it just for this exercise, and revoke the API key in the Claude Console if you created it for this exercise. [Deleting a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/deleting-a-repository)
