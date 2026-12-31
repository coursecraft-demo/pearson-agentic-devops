# Scoping workflow triggers

## What this demo shows

You'll restrict which GitHub accounts can start a coding agent's GitHub Actions job from a comment. You'll test the triggers against a read-only marker workflow using comments from a GitHub App and from your repository owner account, then compare the gate to a static Claude Code workflow example.

## What you need

- Git 2.31 or later, GitHub CLI 2.40 or later, Python 3.9 or later, and Google Chrome (or another current web browser).
- Bash 3.2 or later (Zsh works too) and OpenSSL 1.1.1 or later (macOS `openssl` works too).
- Node.js 20 or later is optional if you want to run `npm test` in `parcel-api-triggers`.
- A personal GitHub account. Standard GitHub-hosted runners are free in public repositories, and creating a private GitHub App is free. See [GitHub Actions billing](https://docs.github.com/en/actions/concepts/billing-and-usage) for limits. No Claude API key or paid service is needed because the active workflow only prints a marker line. (The two Claude Code files under `examples/` stay inactive; turning either example on in a real repository would incur Anthropic API token charges.)

## Set up

1. Copy `files/parcel-api-triggers`, `files/parcel-api-fixtures`, and `files/parcel-api-helpers` side by side into a working folder on your computer, keeping the folders and files inside each folder intact. Open a terminal inside `parcel-api-triggers` and sign in to GitHub CLI with workflow scope:

   ```bash
   gh auth login --hostname github.com --git-protocol https --web --scopes workflow
   ```

2. With your Git commit name and email configured, initialize `main` and commit the six starter files:

   ```bash
   git init -b main
   git add -- .github/workflows/trigger-marker.yml examples/claude-permissive.yml examples/claude-gated.yml README.md package.json src/routes/shipments.ts
   git commit -m 'Add marker workflow and static examples'
   ```

3. Create and push a fresh public practice repository under your GitHub account:

   ```bash
   gh repo create parcel-api-triggers --public --source=. --remote=origin --push
   ```

   In **Settings → Actions → General** on GitHub, allow actions, select **Read repository contents and packages permissions**, leave pull request approval unchecked, and save. Keep repository Actions secrets empty.

4. After `trigger-marker.yml` appears in **Actions**, turn the workflow off while you open issue #1 so opening the issue doesn't start a run:

   ```bash
   gh workflow disable trigger-marker.yml
   gh api 'repos/{owner}/{repo}/actions/workflows' --jq '.workflows[] | {path, state}'
   ```

   Wait until `state` shows `disabled_manually` for `.github/workflows/trigger-marker.yml` (rerun the `gh api` line after a few seconds if `state` still shows `active`). In **Issues**, open a new issue titled **Format delivery dates in local time** with the following body:

   > Update formatDeliveryDate in src/routes/shipments.ts to accept an optional timeZone string (defaulting to UTC) and return a readable date string in that time zone.

   Wait a few seconds for GitHub to drop the `issues` event, confirm issue #1 is open with zero comments, and turn the workflow back on:

   ```bash
   gh workflow enable trigger-marker.yml
   gh api 'repos/{owner}/{repo}/actions/workflows' --jq '.workflows[] | {path, state}'
   ```

   Confirm `state` shows `active` for `.github/workflows/trigger-marker.yml` (rerun the `gh api` line after a few seconds if `state` still shows `disabled_manually`).

5. In [GitHub Apps settings](https://github.com/settings/apps), click **New GitHub App**. Give the app a unique name and enter your `parcel-api-triggers` repository URL as the homepage URL. Clear **Active** under **Webhook**. Under **Repository permissions**, set **Issues** to **Read and write** and leave **Metadata** at **Read-only**; leave all other permissions at **No access**. Select **Only on this account** and create the app. Install the app on **Only select repositories** and choose `parcel-api-triggers`. Generate a private key, save the `.pem` file outside `parcel-api-triggers`, and copy the app's **Client ID**.

6. In the same terminal inside `parcel-api-triggers`, export your session variables and add the copied `files/parcel-api-helpers/bin` folder to `PATH`:

   ```bash
   export GH_TOKEN="$(gh auth token)"
   export GH_NO_UPDATE_NOTIFIER=1
   export workflow='.github/workflows/trigger-marker.yml'
   export fixtures="$(cd ../parcel-api-fixtures && pwd)"
   chmod +x ../parcel-api-helpers/bin/*
   export PATH="$(cd ../parcel-api-helpers/bin && pwd):$PATH"
   ```

7. Replace the two placeholders and run the commands below to mint a one-hour installation token for the GitHub App and export `OUTSIDE_TOKEN` (commands without `OUTSIDE_TOKEN` keep using your owner token in `GH_TOKEN`):

   ```bash
   app_client_id='<your GitHub App Client ID>'
   app_key='<path to your downloaded PEM>'
   repo=$(gh repo view --json nameWithOwner --jq .nameWithOwner)
   b64url() { openssl base64 -A | tr '/+' '_-' | tr -d '='; }
   now=$(date +%s)
   header=$(printf '%s' '{"alg":"RS256","typ":"JWT"}' | b64url)
   claims=$(printf '{"iss":"%s","iat":%s,"exp":%s}' "$app_client_id" "$((now-60))" "$((now+540))" | b64url)
   signed="$header.$claims"
   signature=$(printf '%s' "$signed" | openssl dgst -sha256 -sign "$app_key" | b64url)
   app_jwt="$signed.$signature"
   installation_id=$(GH_TOKEN="$app_jwt" gh api "repos/$repo/installation" --jq .id)
   OUTSIDE_TOKEN=$(GH_TOKEN="$app_jwt" gh api -X POST \
     "app/installations/$installation_id/access_tokens" --jq .token)
   export OUTSIDE_TOKEN
   unset app_jwt signature
   ```

## Steps

1. Read the static permissive Claude Code example (kept outside `.github/workflows/` so GitHub Actions won't run the example):

   ```bash
   cat examples/claude-permissive.yml
   ```

   You should see all 21 lines, including the `issues`, `pull_request_target`, and `issue_comment` triggers and `allowed_non_write_users: "*"`.

2. Read the active marker workflow:

   ```bash
   cat "$workflow"
   ```

   You should see all 17 lines of `.github/workflows/trigger-marker.yml`: the same broad triggers, one `marker` job with `contents: read`, and a single step running `echo 'marker job started'`.

3. Post an `@claude` comment on issue #1 from the GitHub App:

   ```bash
   comment-as outside 'Please check this, @claude.'
   ```

   The `comment-as` helper prints the new issue comment URL.

4. Wait for the marker workflow run and print the result:

   ```bash
   show-marker
   ```

   You should see six lines: `event: issue_comment`, `association: NONE`, `job: marker`, `conclusion: success`, `steps: 3`, and `log: marker job started`.

5. Copy the gated marker workflow (with an empty approved list) over the active workflow:

   ```bash
   cp "$fixtures/marker-gated.yml" "$workflow"
   ```

   The prompt returns with no output.

6. Inspect the diff:

   ```bash
   git --no-pager diff -U1
   ```

   The diff drops `issues` and `pull_request_target`, keeps `issue_comment`, adds `pull_request_review_comment` (both using `types: [created]`), and adds an `if:` condition checking for `@claude` and the commenter's numeric user ID in `fromJSON('[]')`.

7. Commit and push the gated workflow to `main`:

   ```bash
   git commit -am "Restrict marker triggers" && git push
   ```

   Git shows the commit and the push to `main`, the default branch GitHub uses for comment events.

8. Repeat the same comment from the GitHub App:

   ```bash
   comment-as outside 'Please check this, @claude.'
   ```

   The helper prints a second comment URL on issue #1.

9. Check the new marker run:

   ```bash
   show-marker
   ```

   You should see `event: issue_comment`, `association: NONE`, `job: marker`, `conclusion: skipped`, and `steps: 0`.

10. Post the same comment from your repository owner account:

    ```bash
    comment-as maintainer 'Please check this, @claude.'
    ```

    The helper prints the maintainer comment URL on issue #1.

11. Check the new run for the owner comment:

    ```bash
    show-marker
    ```

    You should see `event: issue_comment`, `association: OWNER`, `job: marker`, `conclusion: skipped`, and `steps: 0` because `fromJSON('[]')` is still empty.

12. Look up your numeric GitHub account ID (replace the placeholder with your GitHub username):

    ```bash
    gh api users/<your GitHub username> --jq .id
    ```

    GitHub CLI prints your numeric account ID.

13. Add your numeric GitHub account ID to the approved list (replace the placeholder with the number printed in step 12):

    ```bash
    approve-account <your GitHub account ID>
    ```

    The `approve-account` helper prints a diff replacing `fromJSON('[]')` with `fromJSON('[<your GitHub account ID>]')`.

14. Commit and push the approved ID to `main`:

    ```bash
    git commit -am "Approve maintainer account" && git push
    ```

    Git shows the commit and the push to `main`.

15. Post the maintainer comment again:

    ```bash
    comment-as maintainer 'Please check this, @claude.'
    ```

    The helper prints the new comment URL on issue #1.

16. Check the new run after approving your ID:

    ```bash
    show-marker
    ```

    You should see `event: issue_comment`, `association: OWNER`, `job: marker`, `conclusion: success`, `steps: 3`, and `log: marker job started`.

17. Read the static gated Claude Code example:

    ```bash
    cat examples/claude-gated.yml
    ```

    You should see all 22 lines showing both `created` comment triggers, the same `@claude` and `fromJSON('[]')` condition on the `claude` job, and no `allowed_non_write_users` setting.

## Clean up

Uninstall the GitHub App under **Settings → Applications → Installed GitHub Apps** on GitHub, then delete the app registration under **Settings → Developer settings → GitHub Apps → Advanced**. Delete your downloaded `.pem` file, remove `~/.cache/parcel-api-replay` (where `comment-as` saves the last comment ID), and close the terminal to clear `GH_TOKEN` and `OUTSIDE_TOKEN`. In `parcel-api-triggers` on GitHub, open **Settings → General → Danger Zone** and delete the repository.
