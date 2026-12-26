# Naming a conflict owner

## What this demo shows

You'll keep Claude, a coding agent, off a pull request that has a merge conflict, and hand the conflict to a named
engineer instead. You do it with two new steps in the GitHub Actions workflow that runs Claude.

## What you need

- Git 2.38 or later
- GitHub CLI 2.25 or later
- A web browser and a text editor
- A GitHub account. A free one works. The repository you'll make is private, so its workflow runs use the GitHub Actions
  minutes in your plan, and GitHub charges for usage past them.
- A Claude Console account with API credit, and an API key you create at <https://platform.claude.com>. Anthropic charges
  for the tokens Claude uses each time it runs. In this demo, Claude runs once.

## Set up

The `files` folder holds three versions of `ledger-api`, a small Python service that adds up payments:

- `ledger-api-first`: the project before anyone changed it.
- `ledger-api-pull-request`: the pull request's version, which rounds totals to cents.
- `ledger-api`: the `main` branch when the demo starts, after a teammate's change to the same line.

You'll turn them into a repository with a pull request that can't merge.

### 1. Make the repository

1. Copy the `files` folder to a place you can edit, and open a terminal in your copy.
2. Sign in to GitHub. Choose `GitHub.com` and `HTTPS`, and say yes when it asks to authenticate Git. The `workflow` scope
   lets you push the workflow file:

   ```shell
   gh auth login --scopes workflow
   ```

3. If you've never used Git on this computer, tell it who you are:

   ```shell
   git config --global user.name "<your name>"
   git config --global user.email "<your email>"
   ```

4. Make a working folder and commit the first version:

   ```shell
   cp -r ledger-api-first ledger-api-conflict
   cd ledger-api-conflict
   git init -b main
   git add .
   git commit -m "Initial ledger-api service"
   ```

   Run every command after this one in the `ledger-api-conflict` folder.

5. Commit the pull request's version on its own branch:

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
   sure `ledger-api-conflict` is covered.
2. Store your API key as a repository secret. Run this command, then paste `<your key>` when it asks:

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

1. Open the pull request in your browser and scroll down to the merge box. It says
   `This branch has conflicts that must be resolved` and names `src/handlers/ledger.py`. On the right, nobody is listed
   under **Assignees**.

2. Add this comment to the pull request:

   ```text
   @claude Update the settlement_total docstring to say the total is rounded to cents.
   ```

   Wait for the run to finish, which takes about a minute. The pull request goes from one commit to two. The conflict is
   still there, and there's still no one under **Assignees**.

3. Open `.github/workflows/claude.yml` in your text editor. In the `Checkout repository` step, change `fetch-depth: 1` to
   this, so the test merge has both branches' full history:

   ```yaml
             fetch-depth: 0
   ```

4. Add this step between `Checkout repository` and `Run Claude Code`, with an empty line above and below it. It tries the
   merge and saves whether there's a conflict, and in which files:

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

6. Add this step at the end of the file, with an empty line above it. It labels the pull request, assigns the owner, and
   leaves a comment that names the conflicting file:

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

7. Save the file, then commit it and push it to `main`. GitHub reads the workflow from `main` when a comment starts it:

   ```shell
   git commit -am "Gate Claude on conflicts and assign owner"
   git push
   ```

8. Go back to the pull request and post the same comment again:

   ```text
   @claude Update the settlement_total docstring to say the total is rounded to cents.
   ```

9. When the run finishes, open the **Actions** tab, choose the newest run, and choose the `claude` job.
   `Check branch conflicts` has a check mark, `Run Claude Code` was skipped, and `Assign conflict owner` has a check mark.

10. Open the pull request again. Your username is under **Assignees**, `merge-conflict` is under **Labels**, and there's a
    new comment:

    ```text
    Merge conflict in src/handlers/ledger.py. Assigned @<your GitHub username> to resolve it.
    ```

    The conflict is still there. The named engineer decides which change stays.

Claude writes its reply and its commit message fresh on each run, so yours won't match the video exactly.

## Clean up

1. Delete the repository, which also removes its issues, pull request, label, variable, and secret. The first command gives
   the GitHub CLI permission to delete repositories:

   ```shell
   gh auth refresh --scopes delete_repo
   gh repo delete <your GitHub username>/ledger-api-conflict
   ```

   Type the repository name when it asks you to confirm.

2. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, choose
   **Configure** next to Claude, and uninstall it.
3. If you made an API key only for this demo, delete it in the Claude Console so nobody can use it.
