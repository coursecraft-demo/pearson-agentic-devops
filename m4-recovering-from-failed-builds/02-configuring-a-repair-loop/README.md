# Configuring a repair loop

## What this demo shows

You'll set up a GitHub Actions workflow where Claude Code, Anthropic's coding agent, fixes a pull request that fails its
checks. You'll limit what each repair can change, and stop the repairs after two attempts.

## What you need

- Git 2.31 or later, with your name and email set
- GitHub CLI (`gh`) 2.102 or later
- A web browser and a text editor
- A GitHub account. A free one works. The repository you'll make is public, so its workflow runs are free, but anyone can
  read its logs.
- A Claude Console account with API credit, and an API key from <https://platform.claude.com>. Anthropic charges for the
  tokens Claude Code uses. It runs twice here, and the two runs together should cost less than a dollar.

You don't need Python. The tests run on GitHub, not on your computer.

## Set up

The `files` folder holds three versions of the project. `files/parcel-api` is the `main` branch. The other two are the
branches behind the demo's two pull requests.

### 1. Put the project on GitHub

1. Copy the `files/parcel-api` folder to a place you can edit. Make sure the hidden `.github` folder and `.gitignore` file
   come with it. Open a terminal in your copy, and run every command on this page there.

2. Sign in to GitHub. Choose `GitHub.com` and `HTTPS`, and say yes when it asks to authenticate Git. The `workflow` scope
   lets you push workflow files:

   ```shell
   gh auth login --scopes workflow
   ```

3. Commit the files, then create the repository and push to it:

   ```shell
   git init --initial-branch main
   git add --all
   git commit -m "Add the claude-repair workflow"
   gh repo create parcel-api-repair-loop --public --source . --push
   ```

4. Turn off the `CI Feedback` workflow, so only the repair workflow answers a failed check. If GitHub can't find it yet,
   wait a few seconds and try again:

   ```shell
   gh workflow disable ci-feedback.yml
   ```

### 2. Add the settings the workflow uses

1. Open <https://github.com/apps/claude> and install the Claude GitHub App on your account. Choose **Only select
   repositories** and pick `parcel-api-repair-loop`. If you already have the app, click **Configure** and make sure it
   covers that repository.

2. Save your Claude API key as a repository secret. Paste the key when the command asks for it:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

3. Open <https://github.com/settings/personal-access-tokens/new> and make a fine-grained personal access token. Under
   **Repository access**, choose **Only select repositories** and pick `parcel-api-repair-loop`. Under the repository
   permissions, set **Contents** to **Read and write**.

4. Save that token as the second secret, and paste it when asked:

   ```shell
   gh secret set REPAIR_TOKEN
   ```

5. Create the three labels:

   ```shell
   gh label create repair-attempt-1 --color fbca04
   gh label create repair-attempt-2 --color d93f0b
   gh label create repair-limit-reached --color b60205
   ```

### 3. Push the two branches

1. Make the branch for the second pull request:

   ```shell
   git switch --create add-carrier-pickups
   ```

2. From `files/parcel-api-add-carrier-pickups`, copy `src/parcel/pickups.py` and `tests/integration/test_pickups.py` to the
   same paths in your copy. You'll need to make the `tests/integration` folder. Then commit and push:

   ```shell
   git add --all
   git commit -m "Add carrier pickups"
   git push --set-upstream origin add-carrier-pickups
   ```

   Don't open a pull request for this branch yet.

3. Make the branch for the first pull request, starting from `main`:

   ```shell
   git switch --create add-tracking-route main
   ```

4. From `files/parcel-api-add-tracking-route`, copy `src/parcel/app.py` and `tests/test_shipments.py` to the same paths in
   your copy, replacing `app.py`. Then commit and push:

   ```shell
   git add --all
   git commit -m "Add shipment tracking route"
   git push --set-upstream origin add-tracking-route
   ```

### 4. Let Claude Code repair the first pull request

1. Go back to `main` and open the pull request. Its code is missing an import, so its checks will fail:

   ```shell
   git switch main
   gh pr create --head add-tracking-route --base main --title "Add shipment tracking route" --body "Adds GET /shipments/{tracking_number}, which returns a shipment's tracking status."
   ```

   It's pull request #1 in your repository. In the video it's #12, because that repository had earlier issues.

2. Wait about three minutes, then list the runs:

   ```shell
   gh run list
   ```

   From the bottom up, you should see a `CI` run that failed, a `Claude Repair` run that passed, a `CI` run that passed on
   Claude Code's fix, and a `Claude Repair` run that was skipped.

If the `Claude Repair` run passed but no second `CI` run follows it, Claude Code didn't push its fix. Start it again with the
failed `CI` run's ID, which costs one more Claude Code run:

```shell
gh run rerun <CI run ID> --failed
```

## Steps

### See a repair with no limits

1. Open `.github/workflows/claude-repair.yml` in your editor. The prompt ends with `Find the cause and fix it.` Nothing
   limits how many times Claude Code tries or what it can change.

2. Open the pull request in your browser:

   ```shell
   gh pr view 1 --web
   ```

   Claude Code's commit is there and all checks have passed. **Labels** says **None yet**, so nothing counted the attempt.

### Count the attempts

Go back to `claude-repair.yml` in your editor. Keep the spaces at the start of each line you paste.

3. Let the workflow add labels. Paste this right below `id-token: write`:

   ```yaml
         issues: write
   ```

4. Paste this step right below `steps:`, above the line that starts with `- uses: actions/checkout`:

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

5. Skip the other steps when no attempts are left. Paste this line three times: right below `- uses: actions/checkout@v4`,
   right below `- name: Collect failed logs`, and right below `- name: Repair with Claude Code`:

   ```yaml
           if: steps.gate.outputs.should_repair == 'true'
   ```

### Limit each repair and push the fix

6. Add two rules to the prompt, right below `Find the cause and fix it.`:

   ```yaml
               Never change what a test expects.
               Never edit files unrelated to the failure.
   ```

7. Right below those rules, limit each run to ten turns and to tools that read, search, and edit files:

   ```yaml
             claude_args: |
               --max-turns 10
               --tools "Read,Edit,Glob,Grep"
               --allowedTools "Read,Edit,Glob,Grep"
   ```

8. Those tools can't push, so add a step at the end of the file that does. It uses your own token, so the checks start on
   each fix without anyone's approval:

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

9. Save the file, then commit and push it. GitHub runs this workflow from `main`, so the push turns your limits on:

   ```shell
   git commit -am "Limit the Claude repair loop"
   git push
   ```

   You should see `1 file changed`, and `main -> main` at the end.

### Repair the same pull request again

10. Undo Claude Code's first fix by pushing your own version of the branch over it. The checks fail again, which starts the
    repair workflow:

    ```shell
    git push --force origin add-tracking-route
    ```

11. Wait about two minutes, then open the pull request:

    ```shell
    gh pr view 1 --web
    ```

    You should see the `repair-attempt-1` label, a commit called `Repair attempt for pull request #1`, and
    **All checks have passed**.

12. Click that commit. It should add one line to `src/parcel/app.py`:

    ```python
    from parcel.tracking import shipment_status
    ```

13. Open the repository's **Actions** tab. Click the newest `Repair add-tracking-route` run with a green check, then its
    **repair** job, then **Count repair attempts**. The log says `Repair attempts used on #1: 0 of 2`, and
    **Repair with Claude Code** and **Push the fix** both ran after it.

### Watch the limit stop a repair

14. Open the second pull request, with both attempts already used. Its test calls a server the checks can't reach, so no
    code fix can make it pass. In the video, Claude Code's two attempts are already on this pull request. Here you add both
    labels yourself, so you don't pay for two more runs:

    ```shell
    gh pr create --head add-carrier-pickups --base main --title "Add carrier pickups" --body "Lets parcel-api book carrier pickups through the carrier's sandbox API." --label repair-attempt-1 --label repair-attempt-2
    ```

15. Wait about a minute, then open it:

    ```shell
    gh pr view 2 --web
    ```

    You should see **All checks have failed**, and a third label, `repair-limit-reached`.

16. On the **Actions** tab, click the `Repair add-carrier-pickups` run, then its **repair** job, then **Count repair
    attempts**. You should see these two lines:

    ```text
    Repair attempts used on #2: 2 of 2
    Attempt limit reached. No repair this time.
    ```

    Every step you gave a condition was skipped, so Claude Code never started.

## Clean up

1. Delete the repository, which also removes its pull requests, workflow runs, and secrets. The first command lets the GitHub
   CLI delete repositories:

   ```shell
   gh auth refresh --scopes delete_repo
   gh repo delete <your GitHub username>/parcel-api-repair-loop
   ```

   Type the repository name when it asks you to confirm.

2. Delete the personal access token at <https://github.com/settings/personal-access-tokens>.
3. If you made an API key only for this demo, delete it in the Claude Console.
4. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, click
   **Configure** next to Claude, and uninstall it.
