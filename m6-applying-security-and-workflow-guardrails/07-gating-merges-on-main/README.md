# Gating merges on main

## What this demo shows

Keep a coding agent's pull request from merging into `main` until tests pass against the latest code and someone on the reviewers team approves the change.

## What you need

- Git 2.28 or later, GitHub CLI 2.40 or later, and the current stable version of Google Chrome. GitHub Actions supplies Node.js 22.
- A GitHub account that owns a practice organization where you can create a public repository, manage teams, and install the Claude GitHub App.
- A Claude Console account with API credits and an API key for this demo. Anthropic charges for Claude Code's token usage. GitHub's standard runners are free for this public repository. [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing), [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)

## Set up

1. In your practice organization, create an empty public repository called `parcel-api`. Leave the README, license, and .gitignore options unchecked. Start with no rules on `main`. Under **Settings > Actions > General**, allow GitHub Actions, choose read-only default workflow permissions, and leave **Allow GitHub Actions to create and approve pull requests** unchecked.
2. Copy `files/parcel-api/` to a working folder, including its hidden `.github/` directory. In `.github/workflows/claude.yml`, replace `<your GitHub username>` with your GitHub login, keeping the quotes. Use the same account to open and comment on the pull request.
3. Open a terminal in your copy of `parcel-api`. Sign in to GitHub.com using HTTPS and allow GitHub CLI to authenticate Git. The `workflow` scope allows you to push the workflow files.

   ```sh
   gh auth login --scopes workflow
   ```

   GitHub CLI confirms the login. With your Git author name and email configured, initialize the repository.

   ```sh
   git init --initial-branch=main
   ```

   Git reports an empty repository. Stage the starting files.

   ```sh
   git add --all
   ```

   Git returns to the prompt. Commit the files.

   ```sh
   git commit -m "Add the parcel-api service"
   ```

   Git lists the first commit and its files. Add the URL of your repository.

   ```sh
   git remote add origin "https://github.com/<your GitHub organization>/parcel-api.git"
   ```

   Git returns to the prompt. Push `main`.

   ```sh
   git push -u origin main
   ```

   GitHub shows `main` as the default branch. Wait for the CI workflow's `test` job to pass so you can select it as a required check later.
4. Save your API key as a repository secret named `ANTHROPIC_API_KEY` under **Settings > Secrets and variables > Actions**. Install the Claude GitHub App with access only to `parcel-api`. In your organization, create a visible team called `reviewers`, add yourself, and grant the team **Write** access to `parcel-api`. [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions)
5. Open an issue titled **Charge extra for parcels over 20 kg** with this body.

   > Parcels over 20 kg need a second person to load. Add a 10 dollar handling fee to them in src/rates.js, and add a test for a 25 kg parcel.

6. Create a branch for the agent's starting change.

   ```sh
   git switch -c claude-heavy-parcels
   ```

   Git switches to the new branch. From `files/parcel-api-claude-heavy-parcels/`, copy `src/rates.js` and `test/rates.test.js` over their counterparts in your working folder.

   ```sh
   git commit -am "Charge extra for parcels over 20 kg"
   ```

   Git reports two changed files. Push the branch.

   ```sh
   git push -u origin claude-heavy-parcels
   ```

   Git reports the new remote branch. Open a pull request from it into `main` with the issue title. In the description, use `Closes #<issue number>` to link your issue.

## Steps

1. In the pull request's merge box, look for the failing `test` check and the enabled **Merge pull request** button. Leave the pull request open.
2. On `main`, create `.github/CODEOWNERS` with the line `* @<your GitHub organization>/reviewers`. Commit it directly to `main`. GitHub lists it in the `.github/` directory. [About code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
3. Under **Settings > Branches**, choose **Add classic branch protection rule** for `main`. Require a pull request with one approval and select **Dismiss stale pull request approvals when new commits are pushed** and **Require review from Code Owners**. Require status checks to pass, select **Require branches to be up to date before merging**, and add the `test` check from GitHub Actions. Select **Do not allow bypassing the above settings** and click **Create**. GitHub lists the rule for `main`. [Managing a branch protection rule](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/managing-a-branch-protection-rule)
4. Reload the pull request. The merge box asks for a review and says the branch is out of date. Choose **Update branch** and wait for the required test to fail again.
5. Post `@claude the test check is failing. Fix the code so the tests pass.` as a pull request comment. When Claude Code pushes the fix and CI finishes, reload. The test passes and the merge box still asks for a review.
6. Open **Files changed > Submit review**. GitHub disables **Approve** because you opened the pull request.

## Clean up

Remove the Claude GitHub App's access to `parcel-api`. If you installed it solely for this demo, uninstall it. Delete the practice repository to remove its issue, pull request, branch rule, and Actions secret. Delete the `reviewers` team you created and revoke the demo API key in Claude Console.
