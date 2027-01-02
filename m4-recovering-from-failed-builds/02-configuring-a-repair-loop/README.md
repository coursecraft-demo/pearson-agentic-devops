# Configuring a repair loop

## What this demo shows

You'll set up a GitHub Actions workflow where Claude Code, Anthropic's coding agent, fixes a pull request that fails its
checks. You'll limit what each repair can change, and stop the repairs after two attempts.

## What you need

- Git 2.31 or later, with your name and email set
- GitHub CLI (`gh`) 2.102 or later
- A text editor and a web browser you can sign in to GitHub with. The demo uses Visual Studio Code and Google Chrome.
- A GitHub account. A free account works. You'll use standard GitHub-hosted runners in a public repository, so the runs
  are free and anyone can read their logs. [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- A Claude Console account with API credit, and an API key from <https://platform.claude.com>. Anthropic charges for the
  tokens Claude Code uses. Plan for two Claude Code runs if both repairs work on the first try. A retry uses more API credit.
  [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing)

You don't need Python. The tests run on GitHub, not on your computer.

## Set up

Start with `files/parcel-api`, the `main` branch. The `files` folder also holds both pull request branches and two
earlier versions of `pickups.py` for the carrier pickup branch.

### 1. Put the project on GitHub

1. Copy the `files/parcel-api` folder to a place you can edit. Make sure the hidden `.github` folder and `.gitignore` file
   come with the copy. Open a terminal in your copy, and run every shell command on this page there.

2. Sign in to GitHub. Choose `GitHub.com` and `HTTPS`, and say yes when GitHub CLI asks to authenticate Git. The
   `workflow` scope lets you push workflow files:

   ```shell
   gh auth login --scopes workflow
   ```

3. Commit the files, then create the repository and push to GitHub:

   ```shell
   git init --initial-branch main
   ```

   ```shell
   git add --all
   ```

   ```shell
   git commit -m "Add the claude-repair workflow"
   ```

   ```shell
   gh repo create parcel-api-repair-loop --public --source . --push
   ```

4. Turn off the `CI Feedback` workflow, so only the repair workflow answers a failed check. If GitHub can't find
   `ci-feedback.yml` yet, wait a few seconds and try again.

   ```shell
   gh workflow disable ci-feedback.yml
   ```

   In **Actions**, check that **CI Feedback** is disabled and **CI** and **Claude Repair** are still active.

### 2. Add the settings the workflow uses

1. Open <https://github.com/apps/claude> and install the Claude GitHub App on your account. Choose **Only select
   repositories** and pick `parcel-api-repair-loop`. If you already have the Claude GitHub App, click **Configure** and
   make sure the app covers `parcel-api-repair-loop`.

2. Save your Claude API key as a repository secret. Paste your Claude API key when the command asks for the value:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

3. Open <https://github.com/settings/personal-access-tokens/new> and make a fine-grained personal access token. Under
   **Repository access**, choose **Only select repositories** and pick `parcel-api-repair-loop`. Under the repository
   permissions, set **Contents** to **Read and write**.

4. Save that personal access token as the second secret, and paste your personal access token when asked:

   ```shell
   gh secret set REPAIR_TOKEN
   ```

5. Create the three labels:

   ```shell
   gh label create repair-attempt-1 --color fbca04
   ```

   ```shell
   gh label create repair-attempt-2 --color d93f0b
   ```

   ```shell
   gh label create repair-limit-reached --color b60205
   ```

### 3. Create the starting issues

The demo starts with eleven closed issues, so its first two pull requests are #12 and #13. Create and close issues #1
through #11 in order. Use the title `Seed issue N` for each one, with `N` set to its number. Use
`Historical issue for repository numbering.` as the full body of each issue.

```sh
for number in 1 2 3 4 5 6 7 8 9 10 11; do
  issue_url=$(gh issue create --title "Seed issue $number" --body "Historical issue for repository numbering.") || break
  gh issue close "$issue_url" || break
done
```

Check the **Closed** list under **Issues**. You should see **Seed issue 1** through **Seed issue 11**.

### 4. Push the two branches

1. Make the branch for the second pull request:

   ```shell
   git switch --create add-carrier-pickups
   ```

2. Copy `files/parcel-api-add-carrier-pickups-initial/src/parcel/pickups.py` to `src/parcel/pickups.py` in your copy.
   Create `tests/integration` and copy `tests/integration/test_pickups.py` from `files/parcel-api-add-carrier-pickups`
   to that path in your copy. Commit the two files.

   ```shell
   git add --all
   ```

   ```shell
   git commit -m "Add carrier pickups"
   ```

3. Replace `src/parcel/pickups.py` with the version in `files/parcel-api-add-carrier-pickups-attempt-1/src/parcel/pickups.py`
   and commit the change. Then replace the file with the version in
   `files/parcel-api-add-carrier-pickups/src/parcel/pickups.py` and run the same commit command again. These two commits
   give you the simulated repair history you'll see in the stop test.

   ```shell
   git commit -am "Repair attempt for pull request #13"
   ```

4. Push the branch. You should see `add-carrier-pickups` on GitHub. Wait until the stop test to open its pull request.

   ```shell
   git push --set-upstream origin add-carrier-pickups
   ```

5. Make the branch for the first pull request, starting from `main`:

   ```shell
   git switch --create add-tracking-route main
   ```

6. From `files/parcel-api-add-tracking-route`, copy `src/parcel/app.py` and `tests/test_shipments.py` to the same paths in
   your copy, replacing `app.py`. Then commit and push:

   ```shell
   git add --all
   ```

   ```shell
   git commit -m "Add shipment tracking route"
   ```

   ```shell
   git push --set-upstream origin add-tracking-route
   ```

### 5. Let Claude Code repair the first pull request

1. Go back to `main` and open the pull request. The new route calls `shipment_status` without importing the `shipment_status` function,
   so the checks will fail:

   ```shell
   git switch main
   ```

   ```shell
   gh pr create --head add-tracking-route --base main --title "Add shipment tracking route" --body "Adds GET /shipments/{tracking_number}, which returns a shipment's tracking status."
   ```

   GitHub should open pull request #12, **Add shipment tracking route**.

2. Wait about three minutes, then list the workflow runs:

   ```shell
   gh run list
   ```

   From the bottom up, you should see a `CI` run that failed, a `Claude Repair` run that passed, a `CI` run that passed on
   Claude Code's fix, and a `Claude Repair` run that was skipped.

If the `Claude Repair` run passed and no second `CI` run follows, Claude Code didn't push the fix. Start the failed `CI`
run again with its ID, which costs one more Claude Code run.

```shell
gh run rerun "<CI run ID>" --failed
```

## Steps

### See a repair with no limits

1. Open your `parcel-api` folder in Visual Studio Code, and open `.github/workflows/claude-repair.yml`. The prompt ends
   with `Find the cause and fix it.` Nothing limits how many times Claude Code tries or what files Claude Code can change.

2. Open pull request #12 in your browser:

   ```shell
   gh pr view 12 --web
   ```

   Claude Code's commit is there and **All checks have passed**. **Labels** says **None yet**, because nothing counted the
   attempt.

### Count the attempts

Go back to `claude-repair.yml` in Visual Studio Code. Keep the spaces at the start of each line you paste, so the YAML
indentation matches.

3. GitHub treats pull request labels as issue labels. Add the GitHub Actions permission `issues: write` immediately
   below `id-token: write` to make access explicit.
   [GitHub label permissions](https://docs.github.com/en/rest/issues/labels#add-labels-to-an-issue)

   ```yaml
         issues: write
   ```

4. Paste this step right below `steps:`, above the line that starts with `- uses: actions/checkout@v4`:

   ```yaml
         - name: Count repair attempts
           id: gate
           env:
             GH_REPO: ${{ github.repository }}
             MAX_REPAIR_ATTEMPTS: "2"
           run: |
             used=$(gh pr view "$PR" --json labels --jq '.labels[].name' |
               sed -n 's/^repair-attempt-//p' | sort -n | tail -n 1)
             used=${used:-0}
             echo "Repair attempts used on #$PR:" \
               "$used of $MAX_REPAIR_ATTEMPTS"
             if [ "$used" -ge "$MAX_REPAIR_ATTEMPTS" ]; then
               gh pr edit "$PR" --add-label repair-limit-reached
               echo "Attempt limit reached. No repair this time."
               exit 0
             fi
             gh pr edit "$PR" --add-label "repair-attempt-$((used + 1))"
             echo "should_repair=true" >> "$GITHUB_OUTPUT"
   ```

5. Skip the remaining steps once both attempts are used. Paste this line three times: right below
   `- uses: actions/checkout@v4`, right below `- name: Collect failed logs`, and right below
   `- name: Repair with Claude Code`:

   ```yaml
           if: steps.gate.outputs.should_repair == 'true'
   ```

### Limit each repair and push the fix

6. Add two rules to the prompt, right below `Find the cause and fix it.`:

   ```yaml
               Never change what a test expects.
               Never edit files unrelated to the failure.
   ```

7. Right below those two rules, cap each run at ten turns and restrict Claude Code to tools that read, search, and edit
   files:

   ```yaml
             claude_args: |
               --max-turns 10
               --tools "Read,Edit,Glob,Grep"
               --allowedTools "Read,Edit,Glob,Grep"
   ```

8. With no shell tool, Claude Code can't push, so add a push step at the end of the file. The push step uses your
   personal access token from `REPAIR_TOKEN`, so GitHub Actions starts the pull request checks on each fix without
   anyone's approval:

   ```yaml
         - name: Push the fix
           if: steps.gate.outputs.should_repair == 'true'
           env:
             REPAIR_TOKEN: ${{ secrets.REPAIR_TOKEN }}
           run: |
             git config user.name "parcel-api repair"
             git config user.email "repair@parcel-api.example"
             git commit -am "Repair attempt for pull request #$PR"
             url="https://x-access-token:$REPAIR_TOKEN@github.com"
             git push "$url/$GITHUB_REPOSITORY" "HEAD:$BRANCH"
   ```

9. Save `.github/workflows/claude-repair.yml` in Visual Studio Code (`Command-S` on macOS, `Ctrl+S` on Windows and
   Linux). Open **Source Control**, type `Limit the Claude repair loop` as the commit message, commit on `main`, and click
   **Sync Changes** to push to GitHub. GitHub runs a workflow started by a finished `CI` run from `main`, so pushing turns
   your limits on. After the push, Source Control shows `main` and `origin/main` together on the new commit with no
   outgoing arrow.

   If you prefer to commit and push from the terminal:

   ```shell
   git commit -am "Limit the Claude repair loop"
   ```

   ```shell
   git push
   ```

   You should see `1 file changed`, and `main -> main` at the end.

### Repair the same pull request again

10. Undo Claude Code's first fix by pushing your own version of `add-tracking-route` over the branch on GitHub. The checks
    fail again, which starts the updated repair workflow:

    ```shell
    git push --force origin add-tracking-route
    ```

11. Wait about two minutes, then open pull request #12:

    ```shell
    gh pr view 12 --web
    ```

    You should see the `repair-attempt-1` label, a commit called `Repair attempt for pull request #12`, and
    **All checks have passed**.

12. Click the `Repair attempt for pull request #12` commit. GitHub shows two files changed across the pull request, and the
    repair commit adds one line to `src/parcel/app.py`:

    ```python
    from parcel.tracking import shipment_status
    ```

13. Open the repository's **Actions** tab. Click the newest `Repair add-tracking-route` run with a green check, then the
    **repair** job, then **Count repair attempts**. The log reads `Repair attempts used on #12: 0 of 2`, and
    `actions/checkout@v4`, **Collect failed logs**, **Repair with Claude Code**, and **Push the fix** all finished after
    **Count repair attempts**.

### Watch the limit stop a repair

14. Apply both attempt labels when you open the second pull request. They simulate two attempts already used, so you can
    test the stop without paying for two more Claude Code runs. The test calls `https://sandbox.carrier.internal`,
    which the GitHub Actions runner can't reach.

    ```shell
    gh pr create --head add-carrier-pickups --base main --title "Add carrier pickups" --body "Lets parcel-api book carrier pickups through the carrier's sandbox API." --label repair-attempt-1 --label repair-attempt-2
    ```

15. Wait about a minute, then open pull request #13:

    ```shell
    gh pr view 13 --web
    ```

    You should see two commits named `Repair attempt for pull request #13`, **All checks have failed**, and a third label,
    `repair-limit-reached`.

16. On the **Actions** tab, click the `Repair add-carrier-pickups` run, then the **repair** job, then **Count repair
    attempts**. You should see these two lines:

    ```text
    Repair attempts used on #13: 2 of 2
    Attempt limit reached. No repair this time.
    ```

    After **Count repair attempts**, `actions/checkout@v4`, **Collect failed logs**, **Repair with Claude Code**, and
    **Push the fix** all show as skipped, so Claude Code never started.

## Clean up

1. Delete the repository, which also removes its pull requests, workflow runs, and secrets. The first command lets GitHub
   CLI delete repositories:

   ```shell
   gh auth refresh --scopes delete_repo
   ```

   ```shell
   gh repo delete "<your GitHub username>/parcel-api-repair-loop"
   ```

   Type the repository name when GitHub CLI asks you to confirm.

2. Delete the personal access token at <https://github.com/settings/personal-access-tokens>.
3. If you made an API key only for this demo, delete the key in the Claude Console.
4. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, click
   **Configure** next to Claude, and uninstall the app.
