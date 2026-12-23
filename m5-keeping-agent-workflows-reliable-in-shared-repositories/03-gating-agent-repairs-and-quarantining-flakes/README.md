# Gating agent repairs and quarantining flakes

## What this demo shows

You'll change a GitHub Actions workflow so Claude Code Action, Anthropic's coding agent, starts a repair only when a failed
test fails again on a rerun. Then you'll move a flaky test into its own check, where a failure shows a warning and doesn't
fail the pull request.

## What you need

- Git 2.31 or later
- GitHub CLI 2.6 or later
- A web browser and a text editor
- A GitHub account. A free one works. Workflow runs in a private repository use the Actions allowance in your GitHub plan,
  and GitHub charges for usage past it.
- A Claude Console account with billing set up, and an API key from <https://platform.claude.com>. Anthropic charges you for
  the tokens Claude uses. Claude runs once here, while you set up.

You don't need Python. The tests run on GitHub's runners, not on your computer.

## Set up

This demo starts on GitHub with two open pull requests, so you'll make your own `ledger-api` repository and open both.

The `files` folder holds two versions of the project. `files/ledger-api-main` is the `main` branch. `files/ledger-api` is
the same project with two more files, `ledger_api/export.py` and `tests/unit/test_export.py`, for the second pull request.

### 1. Put the project on GitHub

1. Copy the `files/ledger-api-main` folder to a place you can edit, and rename your copy `ledger-api`. Make sure the hidden
   `.github` folder comes with it.
2. Open a terminal in your `ledger-api` folder. Run every command on this page there.
3. Sign in to GitHub. Choose `GitHub.com` and `HTTPS`, and say yes when it asks to authenticate Git. The `workflow` scope
   lets you push workflow files:

   ```shell
   gh auth login --scopes workflow
   ```

4. Commit the files to a `main` branch:

   ```shell
   git init -b main
   git add .
   git commit -m "Initial ledger-api service with CI and Claude repair workflows"
   ```

5. Create a private repository in your account and push the files to it:

   ```shell
   gh repo create ledger-api --private --source . --push
   ```

### 2. Add the two secrets

1. Save your Claude API key as a repository secret. Paste the key when the command asks for it, so it stays out of your
   terminal history:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

2. Open <https://github.com/settings/personal-access-tokens/new> and make a fine-grained personal access token. Under
   **Repository access**, choose **Only select repositories** and pick `ledger-api`. Under the repository permissions, set
   **Actions**, **Contents**, and **Pull requests** to **Read and write**.
3. Save that token as the second secret, and paste it when asked. The Claude Repair workflow uses it to rerun failed jobs
   and to push fixes:

   ```shell
   gh secret set REPAIR_TOKEN
   ```

### 3. Open the first pull request

The settlement webhook test is made to fail on the first CI attempt and pass on a rerun, but only on the branches
`fix/ledger-doc` and `feat/ledger-export`. Keep both names exactly as they are here.

1. Make the first branch:

   ```shell
   git checkout -b fix/ledger-doc
   ```

2. Add this to the end of `README.md` in your `ledger-api` folder:

   ```markdown

   ## Balances

   Ledger balances and settlement amounts are whole cents, so `balance_cents: 7500` is $75.00.
   ```

3. Commit the change, push it, and open the pull request:

   ```shell
   git commit -am "Explain balance units in the README"
   git push -u origin fix/ledger-doc
   gh pr create --base main --title "Explain balance units in the README" --body "Adds a short README section saying ledger balances are stored in whole cents."
   ```

4. Open the repository in your browser and click **Actions**:

   ```shell
   gh browse
   ```

   Wait until `CI #1` fails and `Claude Repair #1` finishes. This is the one time Claude runs.

5. Find the ID of the failed CI run:

   ```shell
   gh run list --workflow ci.yml
   ```

6. Rerun its failed job, with that ID in place of `<run ID>`:

   ```shell
   gh run rerun <run ID> --failed
   ```

   Wait until `CI #1` turns green and `Claude Repair #2` shows as skipped.

### 4. Open the second pull request

1. Turn CI off for a moment, so this pull request opens with no runs:

   ```shell
   gh workflow disable ci.yml
   ```

2. Make the second branch from `main`:

   ```shell
   git checkout main
   git checkout -b feat/ledger-export
   ```

3. Copy `ledger_api/export.py` from `files/ledger-api` into the `ledger_api` folder of your copy. Then commit it, push it,
   and open the pull request:

   ```shell
   git add ledger_api/export.py
   git commit -m "Add settlement batch export"
   git push -u origin feat/ledger-export
   gh pr create --base main --title "Add settlement batch export" --body "Adds a CSV export of posted settlement batches for month-end reconciliation."
   ```

4. Wait about ten seconds, then turn CI back on:

   ```shell
   gh workflow enable ci.yml
   ```

5. Copy `tests/unit/test_export.py` from `files/ledger-api` into the `tests/unit` folder of your copy. Commit it, and don't
   push it yet:

   ```shell
   git add tests/unit/test_export.py
   git commit -m "Add unit tests for settlement batch export"
   ```

Your pull requests are #1 and #2. In the video they're #14 and #15, because that repository already had earlier issues.

## Steps

### See the problem

1. On the **Actions** tab, click **CI**, then **Explain balance units in the README**. The run is green, on its second
   attempt.
2. Open the **Latest #2** menu and pick **Attempt #1**, then click the **test** job. The log shows that
   `test_settlement_webhook` failed because the `settlement webhook did not arrive within 2 seconds`. This pull request only
   changed the README.
3. Go back to **Actions**, open **Claude Repair #1**, and click the **repair** job. Claude Code Action ran after that first
   failure, for a bug that isn't there.

### Require a second failure

4. In the terminal, switch to `main`, the branch GitHub runs Claude Repair from:

   ```shell
   git checkout main
   ```

5. Replace everything in `.github/workflows/claude-repair.yml` with this, and save it:

   ```yaml
   name: Claude Repair

   on:
     workflow_run:
       workflows: ["CI"]
       types: [completed]

   permissions:
     contents: write
     pull-requests: write
     actions: read

   jobs:
     reproduce:
       if: >-
         github.event.workflow_run.conclusion == 'failure' &&
         github.event.workflow_run.run_attempt == 1 &&
         github.event.workflow_run.event == 'pull_request' &&
         github.event.workflow_run.head_repository.full_name == github.repository
       runs-on: ubuntu-latest
       permissions:
         contents: read
       env:
         RUN_ID: ${{ github.event.workflow_run.id }}
         GH_TOKEN: ${{ secrets.REPAIR_TOKEN }}
       steps:
         - name: Rerun failed CI jobs
           run: gh run rerun "$RUN_ID" --failed -R "$GITHUB_REPOSITORY"

     repair:
       if: >-
         github.event.workflow_run.conclusion == 'failure' &&
         github.event.workflow_run.run_attempt >= 2 &&
         github.event.workflow_run.event == 'pull_request' &&
         github.event.workflow_run.head_repository.full_name == github.repository
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v7
           with:
             ref: ${{ github.event.workflow_run.head_branch }}
         - uses: anthropics/claude-code-action@v1
           with:
             anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
             github_token: ${{ secrets.REPAIR_TOKEN }}
             prompt: |
               CI failed on ${{ github.event.workflow_run.head_branch }}:
               ${{ github.event.workflow_run.html_url }}
               Find the cause in the failed job's log, fix it, and push the fix to a new branch.
             claude_args: "--max-turns 15"
   ```

6. Check what changed:

   ```shell
   git diff .github/workflows/claude-repair.yml
   ```

   You should see a new `reproduce` job that reruns the failed jobs on attempt 1, and a new line in `repair` that makes it
   wait for attempt 2 or later.

7. Commit and push to `main`:

   ```shell
   git commit -am "Require a second failure before repair"
   git push
   ```

### Test the gate

8. Switch to the second pull request's branch and push the commit that's waiting there:

   ```shell
   git checkout feat/ledger-export
   git push
   ```

9. Go to **Actions** and wait for the runs to finish. Open **Claude Repair #3**. The `reproduce` job ran, and `repair` was
   skipped, so Claude never started.
10. Open **Claude Repair #4**. Both jobs were skipped, because the rerun passed.
11. Click **CI**, then **Add settlement batch export**. The run is green on its second attempt. Pick **Attempt #1** from the
    **Latest #2** menu and open the **test** job to see the same webhook test fail.

### Quarantine the flaky test

12. Stay on `feat/ledger-export`. Replace everything in `pyproject.toml` with this, which adds a `quarantine` marker:

    ```toml
    [project]
    name = "ledger-api"
    version = "0.14.0"
    description = "Ledger and settlement service for the core payments team"
    requires-python = ">=3.11"

    [tool.pytest.ini_options]
    testpaths = ["tests"]
    pythonpath = ["."]
    addopts = "--strict-markers"
    markers = [
        "quarantine: flaky tests isolated from blocking CI",
    ]
    ```

13. Replace everything in `tests/integration/test_settlement_webhook.py` with this, which puts the marker on the test:

    ```python
    import pytest


    @pytest.mark.quarantine
    def test_settlement_webhook(settlement_sandbox):
        batch = {"batch_id": "stl_2041", "currency": "USD", "amount_cents": 1250000}
        settlement_sandbox.submit(batch)

        received = settlement_sandbox.wait_for_callback(timeout=2.0)

        if received is None:
            pytest.fail("settlement webhook did not arrive within 2 seconds")
        assert received["batch_id"] == "stl_2041"
        assert received["status"] == "posted"
    ```

14. Check both changes. Only the marker and the tag should be new:

    ```shell
    git diff pyproject.toml tests/integration/test_settlement_webhook.py
    ```

15. Replace everything in `.github/workflows/ci.yml` with this. The `test` job now skips quarantined tests, and a new
    `quarantine` job runs only those tests:

    ```yaml
    name: CI

    on:
      pull_request:

    jobs:
      test:
        runs-on: ubuntu-latest
        steps:
          - uses: actions/checkout@v7
          - uses: actions/setup-python@v7
            with:
              python-version: "3.12"
          - run: pip install pytest
          - run: pytest -m "not quarantine"

      quarantine:
        runs-on: ubuntu-latest
        steps:
          - uses: actions/checkout@v7
          - uses: actions/setup-python@v7
            with:
              python-version: "3.12"
          - run: pip install pytest
          - name: Run quarantined tests
            id: run_quarantine
            continue-on-error: true
            run: pytest -m quarantine
          - name: Warn on quarantined test failure
            if: steps.run_quarantine.outcome == 'failure'
            run: |
              echo "::warning::Quarantined test failed; skipping repair."
              echo "### Quarantined test failed" >> "$GITHUB_STEP_SUMMARY"
              echo "CI stayed green so Claude Repair skipped." >> "$GITHUB_STEP_SUMMARY"
    ```

16. Check the split:

    ```shell
    git diff .github/workflows/ci.yml
    ```

17. Commit and push:

    ```shell
    git commit -am "Quarantine flaky settlement webhook test"
    git push
    ```

### See the result

18. Go to **Actions**, wait for the runs to finish, and open the newest **Add settlement batch export** run, `CI #3`. Both
    `test` and `quarantine` are green. Scroll down to the quarantine summary, which says `Quarantined test failed`.
19. Click the **quarantine** job and expand **Annotations**. You should see one error from the failed test and one warning
    that says `Quarantined test failed; skipping repair.`
20. Go back to **Actions** and open **Claude Repair #5**. Both jobs were skipped, because CI passed.

The quarantine covers only this pull request until you merge it into `main`.

## Clean up

1. Delete the repository, which also removes its pull requests, workflow runs, and secrets. The first command gives the
   GitHub CLI permission to delete repositories:

   ```shell
   gh auth refresh --scopes delete_repo
   gh repo delete <your GitHub username>/ledger-api
   ```

   Type the repository name when it asks you to confirm.

2. Delete the personal access token at <https://github.com/settings/personal-access-tokens>.
3. If you made an API key only for this demo, delete it in the Claude Console so nobody can use it.
