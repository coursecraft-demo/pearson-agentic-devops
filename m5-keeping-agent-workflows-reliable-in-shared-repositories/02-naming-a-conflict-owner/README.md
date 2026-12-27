# Naming a conflict owner

## What this demo shows

You'll add a check to a GitHub Actions workflow so Claude Code skips a pull request with a merge conflict. When the check finds a conflict, the workflow assigns an engineer and names the conflicting file in a comment.

## What you need

- Git 2.38 or later
- GitHub CLI 2.25 or later
- A current web browser and a shell that runs the Git commands below. The demo uses Google Chrome and the `nano` editor.
- A GitHub account. A free account works. Runs in the private repository use your plan's included minutes. GitHub bills extra runner minutes if you have a payment method on file. [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- A [Claude Console](https://platform.claude.com) account with API credits and a Claude API key. Anthropic charges for the tokens Claude uses on the first request. The workflow skips Claude on the second request.

## Set up

The `files` folder holds three versions of `ledger-api`, a small Python service that adds up payments:

- `files/ledger-api-first` holds the files for the first commit.
- `files/ledger-api-pull-request` holds the pull request branch, which rounds totals to cents.
- `files/ledger-api` holds the starting `main` branch, where a teammate changed the same line.

You'll use the three versions to make a pull request with a merge conflict.

### 1. Make the repository

1. Copy the `files` folder to a place you can edit, and open a terminal in your copy.
2. Sign in to GitHub. Choose `GitHub.com` and `HTTPS`, and choose **Yes** when GitHub CLI offers to authenticate Git.
   The `workflow` scope lets you push the workflow file.

   ```shell
   gh auth login --scopes workflow
   ```

3. Make a working folder and initialize Git. Run the rest of the terminal commands in the new `ledger-api-conflict` folder.

   ```shell
   cp -r ledger-api-first ledger-api-conflict
   cd ledger-api-conflict
   git init -b main
   ```

4. Set the name and email Git should put on the commits for this repository, then commit the first version.

   ```shell
   git config user.name "<your name>"
   git config user.email "<your email>"
   git add .
   git commit -m "Initial ledger-api service"
   ```

5. Commit the pull request's version on its own branch.

   ```shell
   git switch -c claude/issue-6
   cp ../ledger-api-pull-request/src/handlers/ledger.py src/handlers/ledger.py
   git commit -am "Round settlement totals to cents"
   ```

6. Commit the teammate's change on `main`:

   ```shell
   git switch main
   cp ../ledger-api/src/handlers/ledger.py src/handlers/ledger.py
   git commit -am "Skip reversed entries in settlement totals"
   ```

7. Create a private repository on GitHub and push both branches:

   ```shell
   gh repo create ledger-api-conflict --private --source . --push
   git push origin claude/issue-6
   ```

### 2. Connect Claude and choose the owner

1. Go to <https://github.com/apps/claude> and install the Claude GitHub App on your account. Choose **Only select
   repositories** and pick `ledger-api-conflict`. If the app is already on your account, choose **Configure** and make
   sure the app has access to `ledger-api-conflict`.
2. Store your API key as a repository secret. Run the command, then paste `<your key>` at the GitHub CLI prompt.

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

3. Save the username of the engineer who gets the conflicts. Use your own, because GitHub only assigns people who have
   access to the repository:

   ```shell
   gh variable set CONFLICT_OWNER --body "<your GitHub username>"
   ```

4. Create the label for pull requests with a conflict:

   ```shell
   gh label create merge-conflict --color d73a4a --description "Pull request has merge conflicts"
   ```

5. Open the repository's **Actions** tab. If GitHub shows **Enable Actions on this repository**, click the button. You should see **All workflows** with no runs yet.

### 3. Add the team's closed issues

The team had already closed seven issues before this pull request. Make them first, so your pull request gets number 8 like
the one in the video:

```shell
gh issue create --title "Reject ledger entries without an id" --body "validate_entry should raise ValueError when id is missing."
gh issue create --title "Add decimal validation for negative amounts" --body "validate_entry should reject negative Decimal amounts."
gh issue create --title "Document @claude usage in README" --body "Explain that any team member can mention @claude on a pull request."
gh issue create --title "Add Claude Code workflow for pull request comments" --body "Run anthropics/claude-code-action@v1 on issue_comment events mentioning @claude."
gh issue create --title "Serialize concurrent @claude runs per pull request" --body "Add a concurrency group on the claude job with cancel-in-progress set to false."
gh issue create --title "Round settlement totals to cents" --body "Update settlement_total in src/handlers/ledger.py to round totals to two decimal places."
gh issue create --title "Skip reversed entries in settlement totals" --body "Ignore entries with reversed set to true when summing settlement totals."
```

Each command prints the new issue's address. Now close them:

```shell
gh issue close 1
gh issue close 2
gh issue close 3
gh issue close 4
gh issue close 5
gh issue close 6
gh issue close 7
```

### 4. Open the pull request

```shell
gh pr create --base main --head claude/issue-6 --title "Round settlement totals to cents" --body "Rounds settlement totals to two decimal places for issue #6."
```

The command prints the pull request's address, which ends in `/pull/8`.

## Steps

1. Open the pull request in your browser and scroll to the merge box. GitHub shows
   `This branch has conflicts that must be resolved` and names `src/handlers/ledger.py`. Under **Assignees**, GitHub shows **No one**.

2. Add this comment to the pull request:

   ```text
   @claude Update the settlement_total docstring to say the total is rounded to cents.
   ```

   When the run finishes, look for a second commit. The merge box still names `src/handlers/ledger.py` and **Assignees** still shows **No one**.

3. Open the workflow in `nano`. The cursor starts on `fetch-depth: 1` in the `Checkout repository` step.

   ```shell
   nano -w +24 .github/workflows/claude.yml
   ```

   Replace the `fetch-depth` line with the line below so Git has both branches' full history for the test merge.

   ```yaml
             fetch-depth: 0
   ```

4. Add the following step between `Checkout repository` and `Run Claude Code`, leaving a blank line on each side. `git merge-tree` tests the merge, and the step saves the result and any conflicting file names.

   ```yaml
         - name: Check branch conflicts
           id: conflict
           env:
             GH_TOKEN: ${{ github.token }}
             PR: ${{ github.event.issue.number }}
           run: |
             base=$(gh pr view "$PR" --json baseRefName -q .baseRefName)
             head=$(gh pr view "$PR" --json headRefName -q .headRefName)
             git fetch origin "$base" "$head"
             if out=$(git merge-tree --write-tree --name-only "origin/$base" "origin/$head"); then
               echo "has_conflict=false" >> "$GITHUB_OUTPUT"
             else
               echo "has_conflict=true" >> "$GITHUB_OUTPUT"
               files=$(echo "$out" | sed -n '2,/^$/p' | sed '/^$/d' | paste -sd , -)
               echo "files=$files" >> "$GITHUB_OUTPUT"
             fi
   ```

5. Add this line directly under `- name: Run Claude Code`, so Claude runs only when there's no conflict:

   ```yaml
           if: steps.conflict.outputs.has_conflict != 'true'
   ```

6. Add the following step at the end of the file after a blank line. When the test merge finds a conflict, the workflow adds a label, assigns the engineer, and comments with the conflicting file names.

   ```yaml
         - name: Assign conflict owner
           if: steps.conflict.outputs.has_conflict == 'true'
           env:
             GH_TOKEN: ${{ github.token }}
             PR: ${{ github.event.issue.number }}
             OWNER: ${{ vars.CONFLICT_OWNER }}
             FILES: ${{ steps.conflict.outputs.files }}
           run: |
             gh pr edit "$PR" --add-label merge-conflict --add-assignee "$OWNER"
             gh pr comment "$PR" --body "Merge conflict in $FILES. Assigned @$OWNER to resolve it."
   ```

   Each `- name:` line starts six spaces in, like the ones already in the file.

7. In `nano`, press **Control+O**, **Return**, and **Control+X** to save and exit. Commit and push the workflow to `main`.

   ```shell
   git commit -am "Gate Claude on conflicts and assign owner" && git push
   ```

   Git reports a change to one file and a push to `main`. GitHub reads the updated workflow from `main` for the next comment.

8. Go back to the pull request and post the same comment again:

   ```text
   @claude Update the settlement_total docstring to say the total is rounded to cents.
   ```

9. When the run finishes, open the **Actions** tab, choose the newest run, and choose the `claude` job.
   GitHub shows check marks next to `Check branch conflicts` and `Assign conflict owner`, and marks `Run Claude Code` as skipped.

10. Open the pull request again. Your username is under **Assignees**, `merge-conflict` is under **Labels**, and there's a
    new comment:

    ```text
    Merge conflict in src/handlers/ledger.py. Assigned @<your GitHub username> to resolve it.
    ```

    The merge box still shows the conflict. The assigned engineer decides which change to keep.

Claude can use different wording in the first reply and commit message each time you run the demo.

## Clean up

1. Delete the repository, which also removes its issues, pull request, label, variable, and secret. The first command gives
   the GitHub CLI permission to delete repositories:

   ```shell
   gh auth refresh --scopes delete_repo
   gh repo delete "<your GitHub username>/ledger-api-conflict"
   ```

   Follow the confirmation prompt to delete the repository.

2. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, choose
   **Configure** next to Claude, and uninstall it.
3. If you made an API key only for this demo, delete it in the Claude Console so nobody can use it.
