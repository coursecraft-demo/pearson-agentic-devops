# Routing review requests by file path

## What this demo shows

You'll add a `CODEOWNERS` file to `main` and see GitHub request reviews from two teams when a pull request opens ready for review.

## What you need

- A [GitHub-supported browser](https://docs.github.com/en/get-started/using-github/supported-browsers), Git 2.46 or later with your name and email set, and GitHub CLI 2.40 or later.
- A GitHub account that can create and administer a public repository and manage teams in a sandbox organization. GitHub's standard hosted runner is free for the public repository. [Runner pricing](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job)
- A Claude Platform account with API billing and an API key. Anthropic charges for the Claude Haiku 4.5 tokens the two workflow runs use. [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing)

## Set up

1. Copy `files/ledger-api` to a working folder. Keep `config/settings.json`, `src/handlers/ledger.py`, `tests/test_ledger.py`, and `.github/workflows/claude.yml` in place, including the hidden `.github` folder. In `claude.yml`, replace both instances of `<your GitHub username>` with the login you'll use to create and comment on both issues.
2. Open a terminal in the copy of `ledger-api`. Initialize `main`, stage the files, and commit. Git should list all four files in the commit.

   ```sh
   git init -b main
   ```

   ```sh
   git add .
   ```

   ```sh
   git commit -m "Prepare the ledger service and currency workflow"
   ```

3. Sign in to the same GitHub account and set GitHub CLI as Git's credential helper. Then replace `<your GitHub organization>` with the sandbox organization's login and create the public repository. GitHub should show your files on `main`.

   ```sh
   gh auth login --hostname github.com --git-protocol https --web --scopes workflow
   ```

   ```sh
   gh auth setup-git --hostname github.com
   ```

   ```sh
   gh repo create "<your GitHub organization>/ledger-api-owners-demo" --public --source . --remote origin --push
   ```

4. In the sandbox organization, use visible teams named `handlers` and `config`. If you create the teams for practice, add your account to both. In the new repository's **Settings**, give both teams **Write** access and check that **Issues** is enabled.
5. In **Settings → Actions → General**, allow `actions/checkout` and `anthropics/claude-code-action` to run and select **Allow GitHub Actions to create and approve pull requests**. In **Settings → Secrets and variables → Actions**, create a repository secret named `ANTHROPIC_API_KEY` and paste your API key as its value.
6. With the account you named in the workflow, open issues #1 and #2 before creating any pull requests. Give both the same title and body.

   **Title**  
   Add default currency helper and switch default to EUR

   **Body**

   ```text
   Please update `config/settings.json` to change `default_currency` from USD to EUR, and add a `get_default_currency()` helper in `src/handlers/ledger.py` that reads `default_currency` from `load_settings()`. Add a brief test in `tests/test_ledger.py`.
   ```

## Steps

1. On issue #1, post the comment below. In **Actions**, wait for the **Claude** run to succeed. Open the pull request linked from the issue. Check that `github-actions[bot]` opened it ready for review against `main` and **Reviewers** shows no requests. In **Files changed**, look for `USD` changing to `EUR` in `config/settings.json`, a new helper in `src/handlers/ledger.py`, and a test in `tests/test_ledger.py`. Leave the pull request open and unmerged.

   ```text
   @claude please handle this issue.
   ```

2. On `main`, use **Code → Add file → Create new file** to create `.github/CODEOWNERS`. Replace `<your GitHub organization>` in all three lines with the organization login. Commit directly to `main` and open the committed file. GitHub should show **This CODEOWNERS file is valid.**

   ```text
   /src/handlers/ @<your GitHub organization>/handlers
   /config/ @<your GitHub organization>/config
   /.github/workflows/ @<your GitHub organization>/handlers
   ```

3. On issue #2, post the same comment. Wait for the second **Claude** run to succeed and open the linked pull request. The same bot should open it ready for review against `main`. Check **Reviewers** for `config` and `handlers` with Code Owner shields, then open **Files changed** to compare the same three paths.

   ```text
   @claude please handle this issue.
   ```

## Clean up

Delete the practice repository in **Settings → General → Danger Zone**. GitHub removes its issues, pull requests, workflow runs, and repository secret. Delete the teams and revoke the API key if you created them just for the demo.
