# Validating workflow YAML

## What this demo shows

You'll use actionlint to find and fix two mistakes in a GitHub Actions workflow before you commit and push the file.

## What you need

- Git 2.39 or later, with your commit name and email set.
- [actionlint](https://github.com/rhysd/actionlint/blob/v1.7.12/docs/install.md) 1.7.12 or later.
- A text editor that can jump to line numbers. The shortcuts below are for the macOS `nano` command when it opens UW PICO 5.09.
- A current web browser and a GitHub account. Set up Git to push to GitHub over HTTPS. If you use a
  [personal access token (classic)](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/scopes-for-oauth-apps),
  give the token the `repo` and `workflow` scopes to push workflow files to a private repository.

A GitHub Free account is enough. No workflow runs in this demo, so you won't need the Claude GitHub App or an API key.

## Set up

1. Copy the whole `files/checkdesk` folder to a place you can edit. The draft is at
   `files/checkdesk/.github/workflows/claude.yml` in your download. Copy the hidden `.github` folder too.
2. On GitHub, [create a private repository](https://github.com/new) named `checkdesk`. Leave the README,
   `.gitignore`, and license options off so the repository starts empty. If you pick a different name, use that name in the remote URL below.
3. Open a terminal in your copy of `checkdesk` and initialize the repository on `main`.

   ```bash
   git init -b main
   ```

4. Stage the service files, leaving the draft untracked.

   ```bash
   git add README.md pyproject.toml src tests
   ```

   ```bash
   git commit -m "Add the checkdesk service"
   ```

5. Replace `<your GitHub username>` in the URL and push the first commit.

   ```bash
   git remote add origin "https://github.com/<your GitHub username>/checkdesk.git"
   ```

   ```bash
   git push -u origin main
   ```

6. Confirm the draft is the only untracked file.

   ```bash
   git status --short
   ```

   You should see `?? .github/`.

## Steps

1. Check the draft from the `checkdesk` directory.

   ```bash
   actionlint
   ```

   Both errors point to `.github/workflows/claude.yml`. At `9:13`, actionlint reports that `created` is an invalid activity type for `issues`. At `24:7`, actionlint reports that `issue` is an unknown permission scope.
2. Open the draft. If you use another editor, open the same file and use the editor's go-to-line command for the next two steps.

   ```bash
   nano .github/workflows/claude.yml
   ```

   You should see the `issues` trigger near the top.
3. Press Control-W, then Control-T. At the line-number prompt, enter `9` and press Return. The cursor lands on the
   `types` line under `issues`. Press Control-K to cut the line, then type the replacement with four leading spaces and press Return.

   ```yaml
       types: [opened, assigned]
   ```

   The trigger now covers new issues and issue assignments.
4. Press Control-W, then Control-T. Enter `24` and press Return. The cursor lands on `issue: write`. Press Control-K
   and type the replacement with six leading spaces, then press Return.

   ```yaml
         issues: write
   ```

   The permission now reads `issues`, with an s.
5. Press Control-O, then Return to save to the same file. When the editor reports `Wrote 37 lines`, press Control-X to return to the terminal. Check the draft again.

   ```bash
   actionlint
   ```

   The prompt should return without any diagnostics.
6. Commit the corrected workflow.

   ```bash
   git add .github/workflows/claude.yml && git commit -m "Add the Claude Code workflow"
   ```

   Git should report one new file with 37 insertions.
7. Push the commit to `main`.

   ```bash
   git push
   ```

   The push should report `main -> main`.
8. Open your repository on GitHub and select **Actions**. Select **Claude Code** under **Workflows**. You should see a
   link to `claude.yml` and the message “This workflow has no runs yet.” The YAML lists issue and pull request events,
   so pushing the commit leaves the run history empty.

## Clean up

In the private repository you created, open **Settings** and select **Delete this repository** under **Danger Zone**.
Follow GitHub's prompts. You can then delete your local copy of `checkdesk`.
