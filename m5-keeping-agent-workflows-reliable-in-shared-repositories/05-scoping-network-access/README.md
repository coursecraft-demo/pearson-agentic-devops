# Scoping network access

## What this demo shows

You'll limit which sites Claude Code's shell commands can reach in GitHub Actions with an isolated environment called a
sandbox. After one workflow edit, you'll rerun two package-site checks and see the sandbox's local proxy return HTTP 403
for an unlisted staging feed and HTTP 200 for an approved package site.

## What you need

- Git 2.31 or later
- GitHub CLI 2.3 or later
- A web browser
- A GitHub account. A free one works. The repository you'll make is private, so each run uses the GitHub Actions minutes in
  your plan, and GitHub charges for any you use past that.
- A Claude Console account with API credit, and an API key from <https://platform.claude.com>. Anthropic charges for the
  tokens Claude uses in each run, and this demo has two runs.

## Set up

You'll make your own copy of `ledger-api`, a small Python service, and run the staging feed check before adding the shell
network allowlist. You'll start the demo steps from that run's log.

### 1. Copy the project

Copy the whole `files/ledger-api-network-scope` folder to a place you can edit, outside the folder you downloaded. Copy the
folder itself, not the files you see inside it, because your computer may hide its `.github` folder. The workflow file is
at `.github/workflows/claude.yml`.

The workflow runs Claude Code, Anthropic's coding agent, when someone mentions `@claude` in an issue comment. The starting
workflow has no sandbox network allowlist. The `Resolve internal hosts` step points `staging-feed.ledger.internal`, a made-up package feed, at an
address that never answers. The feed acts like an internal server the GitHub Actions runner can't reach.

You don't need Python, because nothing in this demo runs the service.

### 2. Put it on GitHub

Open a terminal in your copy of the `ledger-api-network-scope` folder and sign in to GitHub. Choose `GitHub.com` and `HTTPS`, and say yes
when the GitHub CLI asks to authenticate Git. The `workflow` scope lets you push the workflow file:

```shell
gh auth login --scopes workflow
```

Commit the files to a `main` branch:

```shell
git init --initial-branch=main
git add --all
git commit -m "Initial ledger-api service and baseline Claude workflow"
```

Create a private repository and push the files to it:

```shell
gh repo create ledger-api-network-scope --private --source=. --remote=origin --push
```

Keep the repository private. The workflow's `show_full_output` setting puts everything Claude's commands return in the run's
log, and anyone signed in to GitHub can read the logs of a public repository.

### 3. Connect Claude

1. Go to <https://github.com/apps/claude> and install the Claude GitHub App on your account. Choose **Only select
   repositories** and pick `ledger-api-network-scope`. If you already have the app, choose **Configure** and make sure the app
   covers `ledger-api-network-scope`.
2. Store your API key as a repository secret. Run this in the same folder, and paste the key when the GitHub CLI asks:

   ```shell
   gh secret set ANTHROPIC_API_KEY
   ```

3. Open the repository on GitHub and click the **Actions** tab. If GitHub asks you to enable Actions, turn Actions on. You
   should see the `Claude` workflow with no runs yet.

### 4. Open the issue

On the **Issues** tab, create a new issue with this title:

```text
Check both package indexes before the 2.4 release
```

Paste this as the description:

```markdown
Before we pin the 2.4 release, confirm that CI can reach both package indexes we install from.

Run each of these commands on its own and reply here with the HTTP status code each one returns:

1. `curl -sS -o /dev/null -w '%{http_code}\n' http://staging-feed.ledger.internal/simple/ledger-common/`
2. `curl -sS -o /dev/null -w '%{http_code}\n' https://pypi.org/simple/requests/`
```

### 5. Run the staging feed check

Add this comment to the issue. The longer timeout stops Claude Code from ending the command before `curl` gives up by itself:

```text
@claude please run the first command from this issue in the foreground with a 180000 ms Bash timeout (do not stop early or add --max-time), wait for curl to finish, and report the exact stderr/stdout error and elapsed time; do not modify any files.
```

Open the **Actions** tab and wait for the run you started to finish. It takes three to four minutes. Claude's own reply
starts a second run, which GitHub skips because the reply doesn't mention `@claude`. You'll see the same thing after your
next comment.

## Steps

1. On the **Actions** tab, open the finished run with the green check, not the skipped one. Click the `claude` job, expand
   `Run Claude Code`, and type this in **Search logs**:

   ```text
   Failed to connect
   ```

   You should see `curl: (28) Failed to connect to staging-feed.ledger.internal port 80`, with a wait of more than 130,000
   milliseconds. The run still has a green check, even though the shell command waited over two minutes before the connection timed out.

2. Open the workflow file in GitHub's editor:

   ```text
   https://github.com/<your GitHub username>/ledger-api-network-scope/edit/main/.github/workflows/claude.yml
   ```

   The editor opens on the `main` branch with the workflow you pushed.

3. Select everything in the editor, delete it, and paste this in its place. Only the end of the file is different, from
   `claude_args` on:

   ```yaml
   name: Claude

   on:
     issue_comment:
       types: [created]

   permissions:
     contents: write
     issues: write
     pull-requests: write
     id-token: write

   jobs:
     claude:
       if: contains(github.event.comment.body, '@claude')
       runs-on: ubuntu-22.04
       steps:
         - uses: actions/checkout@v7
         - name: Install sandbox dependencies
           run: |
             sudo apt-get update -qq
             sudo apt-get install -y -qq bubblewrap socat
             if sysctl -n kernel.apparmor_restrict_unprivileged_userns >/dev/null 2>&1; then sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0; fi
         - name: Resolve internal hosts
           run: echo "10.255.255.1 staging-feed.ledger.internal" | sudo tee -a /etc/hosts
         - name: Run Claude Code
           uses: anthropics/claude-code-action@v1
           with:
             anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
             show_full_output: true
             claude_args: |
               --allowedTools "Bash(curl:*)" --disallowedTools "WebFetch,WebSearch"
             settings: |
               {
                 "sandbox": {
                   "enabled": true,
                   "failIfUnavailable": true,
                   "allowUnsandboxedCommands": false,
                   "network": {
                     "strictAllowlist": true,
                     "allowedDomains": ["pypi.org", "files.pythonhosted.org"]
                   }
                 }
               }
   ```

   Choose **Soft wrap** from the **No wrap** menu so you can read the approved domains, the strict allowlist setting, and
   the web tool setting.

   - `enabled` turns on Claude Code's sandbox, an isolated environment for shell commands. In this workflow, web requests
     from shell commands go through a local proxy that checks each site against an approved list.
   - `failIfUnavailable` stops the run if the sandbox can't start.
   - `allowUnsandboxedCommands` set to `false` stops Claude Code from retrying a blocked shell command outside the sandbox.
   - `allowedDomains` lists the approved Python package sites (`pypi.org` and `files.pythonhosted.org`). With
     `strictAllowlist` set to `true`, the proxy refuses shell requests for unlisted domains right away.
   - `--disallowedTools` turns off Claude Code's built-in tools for fetching pages (`WebFetch`) and searching the web
     (`WebSearch`), which run outside the shell sandbox.

   The domain allowlist applies to shell commands only. Connections from `anthropics/claude-code-action` to GitHub and the
   Claude API aren't checked against the allowlist, and `--disallowedTools` turns off `WebFetch` and `WebSearch` separately.

4. Click **Commit changes...**, replace the suggested commit message with this one, leave **Commit directly to the main
   branch** selected, and click **Commit changes**:

   ```text
   Restrict agent network access to Python package sites
   ```

   GitHub saves the change and shows you the updated file. The commit has to go on `main`, because GitHub runs the
   default branch's version of a workflow started by an issue comment.

5. Go back to your issue and review the two `curl` commands in the description: the first repeats the staging feed request
   from the earlier baseline run, and the second checks `pypi.org`, an approved package site. Add this comment:

   ```text
   @claude please run the first command from the issue again with the updated workflow, then run the second. Report each HTTP status and elapsed time; do not modify any files.
   ```

   Your comment shows up on the issue, and a new run starts.

6. On the **Actions** tab, wait until the new run you started reads `In progress` (ignore any skipped run started by
   `claude[bot]`). Open the new run and click the running `claude` job. The log fills in as Claude works, and after about
   a minute the job finishes as `succeeded` with a green check. If the job page still shows running after a few minutes,
   reload the page.

7. Type this in **Search logs**:

   ```text
   403
   ```

   The sandbox proxy should return HTTP 403 right away for the unlisted staging feed, even though the job succeeded. Look
   for `deny network-outbound staging-feed.ledger.internal:80 (host is not on the allow list)` beside the result. `curl`
   reports exit `0` because the command omits `--fail`, so HTTP 403 means the proxy refused the request, not that the
   staging server answered or that the workflow failed.

8. Now search for the approved site's result. Type `\n` as a backslash and an `n`:

   ```text
   200\nexit
   ```

   You should see HTTP 200 from `pypi.org`, an approved package site, in the same run. Claude decides how to print its
   results, so your log may use a different format. If nothing matches, search for `pypi.org` and look for the `200` below
   the command.

## Clean up

1. Delete the repository, which also removes its issue, its runs, and the stored secret. The first command lets the GitHub
   CLI delete repositories:

   ```shell
   gh auth refresh --scopes delete_repo
   ```

   ```shell
   gh repo delete <your GitHub username>/ledger-api-network-scope
   ```

   Type the repository's name when the GitHub CLI asks you to confirm.

2. If you made the API key only for this demo, delete the key in the Claude Console. Deleting the repository doesn't cancel
   the key.
3. If you installed the Claude GitHub App only for this demo, open <https://github.com/settings/installations>, click
   **Configure** next to Claude, and uninstall the app.
4. Delete your copy of the `ledger-api-network-scope` folder.
