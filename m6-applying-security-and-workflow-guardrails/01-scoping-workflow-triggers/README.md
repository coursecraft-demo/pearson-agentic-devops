# Scoping workflow triggers

## What this demo shows

Make a Claude Code job in GitHub Actions run only when a new comment mentions `@claude` and comes from an owner, member, or collaborator. Check the job with a comment from a GitHub App and one from the repository owner.

## What you need

- Git 2.31 or later, GitHub CLI 2.40 or later, and a current Google Chrome browser.
- Bash 3.2 or later and OpenSSL 1.1.1 or later (the OpenSSL-compatible `openssl` on macOS also works). Node.js 20 or later is optional for running the starter project’s test command.
- A personal GitHub account and a Claude API account with billing enabled. Standard GitHub-hosted runners are free in public repositories. Anthropic charges for the tokens the Claude Code job uses. [GitHub Actions billing](https://docs.github.com/en/actions/concepts/billing-and-usage) and [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing).

## Set up

1. Copy `files/parcel-api-triggers` to a working folder, keeping `.github/workflows/claude.yml` at its original path. Open a terminal in the copy. Sign in as your GitHub account and authorize Git access.

   ```bash
   gh auth login --hostname github.com --git-protocol https --web --scopes workflow
   ```

2. With your Git commit name and email configured, initialize `main` and commit the four starter files.

   ```bash
   git init -b main
   ```

   ```bash
   git add -- .github/workflows/claude.yml README.md package.json src/routes/shipments.ts
   ```

   ```bash
   git commit -m 'Add the parcel-api starter files'
   ```

3. Create and push a fresh public practice repository under your own account.

   ```bash
   gh repo create parcel-api-triggers --public --source=. --remote=origin --push
   ```

   In **Settings → Actions → General**, allow actions and choose **Read repository contents and packages permissions**. Keep the Claude API key out of the repository’s secrets until the guard is in place.

4. After the workflow appears in **Actions**, turn it off while you open issue #1.

   ```bash
   gh workflow disable claude.yml
   ```

   In **Issues**, open **Format delivery dates in local time** with this body:

   > Update formatDeliveryDate in src/routes/shipments.ts to accept an optional timeZone string (defaulting to UTC) and return a readable date string in that time zone.

   Check that the issue is open and has no comments, then turn the workflow back on.

   ```bash
   gh workflow enable claude.yml
   ```

5. In [GitHub Apps settings](https://github.com/settings/apps), register a private GitHub App with a unique name and your practice repository as its homepage. Turn off webhooks. Set **Issues** to **Read and write** and leave **Metadata** at **Read-only**. Leave all other repository permissions off. Choose **Only on this account**, then install it on just `parcel-api-triggers`. Generate a private key, save the PEM outside the repository, and copy the app’s Client ID.

6. In the same terminal, replace the two placeholders and run this block to sign in as the app and get its one-hour installation token. GitHub CLI keeps using your owner account for commands without `GH_TOKEN`.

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
   unset app_jwt signature
   ```

## Steps

1. Read the starter workflow. Find the issue, pull request, and comment triggers and the `allowed_non_write_users` input.

   ```bash
   cat .github/workflows/claude.yml
   ```

2. Post from the app. The command prints a link to the new comment.

   ```bash
   GH_TOKEN="$OUTSIDE_TOKEN" gh issue comment 1 --body '@claude please fix this'
   ```

   Refresh **Actions** until the app’s new run appears. Open it and check that the `claude` job started. The job can fail while the Claude API key is unset.

3. Replace the workflow with the guarded version.

   ```bash
   cat <<'EOF' > .github/workflows/claude.yml
   name: Claude Code

   on:
     issue_comment:
       types: [created]
     pull_request_review_comment:
       types: [created]

   jobs:
     claude:
       if: |
         contains(github.event.comment.body, '@claude') &&
         contains(fromJSON('["OWNER","MEMBER","COLLABORATOR"]'),
           github.event.comment.author_association)
       runs-on: ubuntu-latest
       steps:
         - name: Check out repository
           uses: actions/checkout@v4
         - name: Run Claude Code
           uses: anthropics/claude-code-action@v1
           with:
             anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
             github_token: ${{ secrets.GITHUB_TOKEN }}
   EOF
   ```

   ```bash
   git --no-pager diff -U1
   ```

   The diff should show two new-comment triggers, the job’s author and mention check, and the removal of `allowed_non_write_users`.

   ```bash
   git commit -am 'Restrict workflow triggers'
   ```

   ```bash
   git push
   ```

   Check that `main` on GitHub has the new commit.

4. Post the same comment as the app again.

   ```bash
   GH_TOKEN="$OUTSIDE_TOKEN" gh issue comment 1 --body '@claude please fix this'
   ```

   Open the new run in **Actions**. The `claude` job should say **Skipped**, with no steps or run time.

5. In **Settings → Actions → General → Workflow permissions**, choose **Read and write permissions** and save. Create a Claude API key for this exercise and enter it at the secret prompt.

   ```bash
   gh secret set ANTHROPIC_API_KEY
   ```

   Comment from the repository owner’s GitHub CLI login.

   ```bash
   gh issue comment 1 --body '@claude please fix this'
   ```

   Open the newest run in **Actions**. The owner’s comment should start the `claude` job.

## Clean up

Uninstall the GitHub App from your account’s **Installed GitHub Apps** settings, then delete its registration under **Developer settings → GitHub Apps → Advanced**. Delete its downloaded PEM and close the terminal to discard the token. In the practice repository’s **Settings → General → Danger Zone**, delete the repository. Revoke the exercise’s API key in the Claude Console.
