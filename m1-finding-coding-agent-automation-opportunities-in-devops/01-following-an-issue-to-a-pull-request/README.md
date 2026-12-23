# Following an issue to a pull request

## What this demo shows

You'll hand a GitHub issue to Claude Code with one comment, follow its run in GitHub Actions, and check the pull request
that comes out before anyone merges it.

## What you need

- Git 2.31 or later, with your name and email set
- GitHub CLI (`gh`) 2.0 or later
- A current web browser
- A GitHub account. The repository you make is public, so its GitHub Actions runs and branch protection are free.
- An Anthropic API key from the [Claude Console](https://platform.claude.com). This one costs money: Anthropic charges for
  the tokens Claude Code uses each time you hand it an issue, so add credit before you start.

## Set up

You'll make a small billing service repository on GitHub, with the workflow that runs Claude Code already in it. The
commands work in any terminal.

1. Copy the whole `files/billing-api-preview` folder to a place you can edit. It has a `.github` folder and a `.gitignore`
   file, which your computer may hide because their names start with a dot. In your copy, open
   `.github/workflows/claude.yml`, replace `<your GitHub username>` with your own username, and keep the quotes. The
   workflow only answers comments from that user.

2. Open a terminal in your copy of the `billing-api-preview` folder and commit the files:

   ```shell
   git init --initial-branch main
   git add --all
   git commit -m "Add the billing-api service"
   ```

3. Sign in to GitHub. Choose HTTPS, and answer yes when it offers to sign Git in too. The `workflow` permission lets you
   push workflow files.

   ```shell
   gh auth login --scopes workflow
   ```

4. Create the repository and push to it:

   ```shell
   gh repo create billing-api-preview --public
   ```

   ```shell
   git push https://github.com/<your GitHub username>/billing-api-preview.git main
   ```

   The push starts the Tests workflow. Open the repository's **Actions** tab and wait for that run to pass.

5. On the repository's **Issues** tab, open a new issue. It has to be the first one, because the workflow has
   Claude Code write `Closes #1` in its commit. Give it this title:

   ```text
   Update pytest to 9.2.0
   ```

   And this description:

   ```markdown
   ## Goal

   Update pytest, the test runner in `requirements.txt`, from 9.1.1 to 9.2.0.

   ## File to change

   `requirements.txt`

   ## Done when

   `pytest` passes with the new version installed.
   ```

6. Make the token the workflow uses to comment, push its branch, and open the pull request. On GitHub, go to
   **Settings > Developer settings > Personal access tokens > Fine-grained tokens** and click **Generate new token**. Under
   **Repository access**, pick **Only select repositories** and choose `billing-api-preview`. Under **Permissions**, give it
   read and write access to **Contents**, **Issues**, and **Pull requests**. Generate the token and copy it.

7. Save the token and your Anthropic API key as Actions secrets. Each command asks for the value, so paste it there:

   ```shell
   gh secret set PR_TOKEN --repo <your GitHub username>/billing-api-preview
   ```

   ```shell
   gh secret set ANTHROPIC_API_KEY --repo <your GitHub username>/billing-api-preview
   ```

8. Protect `main`, so a pull request needs a passing test and one approving review, even from you. Save this as
   `protection.json` in your `billing-api-preview` folder:

   ```json
   {
     "required_status_checks": {
       "strict": true,
       "contexts": [
         "test"
       ]
     },
     "enforce_admins": true,
     "required_pull_request_reviews": {
       "dismiss_stale_reviews": true,
       "require_code_owner_reviews": false,
       "required_approving_review_count": 1
     },
     "restrictions": null
   }
   ```

   Then apply it:

   ```shell
   gh api --method PUT repos/<your GitHub username>/billing-api-preview/branches/main/protection --input protection.json
   ```

   GitHub prints the saved settings.

## Steps

1. On the **Issues** tab, open **Update pytest to 9.2.0**. The issue names one file to change, `requirements.txt`, and says
   `pytest` has to pass.

2. Add this comment to the issue and click **Comment**:

   ```text
   @claude Update pytest from 9.1.1 to 9.2.0 in requirements.txt only. Install requirements, run pytest, and commit the passing change with Closes #1. Do not open a pull request; the workflow opens it.
   ```

   A new comment says Claude Code is working. It shows up under your username, because the workflow posts with your token.

3. Wait for that comment to say Claude finished, which takes about a minute, then click its **View job** link. The run
   should show **Success**.

4. Click the **claude** job. **Run Claude Code** is the only step that runs the agent. **Open pull request** is a separate
   step after it.

5. Click **Open pull request** to see its log. The step ran `gh pr create` and printed the pull request's address. Click
   that address.

6. Read the pull request's summary. It says pytest moves from 9.1.1 to 9.2.0 in `requirements.txt` only, and that pytest
   passes. That's still the agent's word, so check it next.

7. Give the Tests workflow a few seconds to finish, reload the page, and scroll to the checks. You should see **All checks
   have passed**.

8. Click **Files changed**. Only `requirements.txt` is listed, and only the pytest line changed:

   ```diff
    black==26.10.1
   -pytest==9.1.1
   +pytest==9.2.0
   ```

9. Click **Conversation** and scroll to the merge button. **Merge pull request** is disabled, because `main` needs an
   approving review and you can't approve a pull request opened under your own name.

## Clean up

1. Delete the repository. Open its **Settings**, scroll to **Danger Zone**, and click **Delete this repository**. That
   removes the issue, the pull request, and both secrets with it.
2. Delete the token on the **Fine-grained tokens** page where you made it.
3. If you made the Anthropic API key for this demo, delete it in the Claude Console.
