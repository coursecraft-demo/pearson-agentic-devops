# Validating workflow YAML

## What this demo shows

You'll check a GitHub Actions workflow file with `actionlint` on your own computer, fix the two mistakes it finds, and
push the clean file to GitHub. You catch the typos before they reach your main branch.

## What you need

- Git 2.39 or later, with your name and email set
- [actionlint](https://github.com/rhysd/actionlint/blob/main/docs/install.md) 1.7.12 or later
- A text editor
- A GitHub account that Git on your computer can push to. If Git signs in with a personal access token (classic), the
  token needs the `repo` and `workflow` scopes, because GitHub refuses a workflow file from a token without `workflow`.

There's nothing to pay for. The workflow never runs in this demo, so you don't need the Claude GitHub App or a Claude API
key.

## Set up

1. Copy the whole `files/checkdesk` folder to a place you can edit. Your teammate's draft workflow is inside it at
   `.github/workflows/claude.yml`. Your computer may hide the `.github` folder, but it comes along when you copy the
   whole `checkdesk` folder.
2. On GitHub, [create a new repository](https://github.com/new) named `checkdesk`. Make it private, and don't add a
   README, a `.gitignore` file or a license. If you already have a repository with that name, pick another name and use
   it in step 5.
3. Open a terminal in your copy of the `checkdesk` folder and make it a Git repository:

   ```bash
   git init -b main
   ```

4. Commit everything except the draft workflow:

   ```bash
   git add README.md pyproject.toml src tests
   git commit -m "Add the checkdesk service"
   ```

5. Connect the folder to your GitHub repository and push:

   ```bash
   git remote add origin https://github.com/<your GitHub username>/checkdesk.git
   git push -u origin main
   ```

6. Make sure the draft is the only thing left to commit:

   ```bash
   git status --short
   ```

   You should see `?? .github/`.

## Steps

1. Check the draft. With no file named, `actionlint` checks every workflow file in `.github/workflows`:

   ```bash
   actionlint
   ```

   You should see two errors. Each one starts with the file name, the line and the column:

   - `.github/workflows/claude.yml:9:13` says `created` is an invalid activity type for the `issues` event.
   - `.github/workflows/claude.yml:24:7` says `issue` is an unknown permission scope.

2. Open the draft in your text editor. On macOS or Linux, you can use `nano`:

   ```bash
   nano .github/workflows/claude.yml
   ```

3. Replace line 9, under `issues:`, so the workflow starts when someone opens or assigns an issue. Keep the four spaces
   at the start:

   ```yaml
       types: [opened, assigned]
   ```

4. Replace line 24, under `permissions:`, with the permission's real name. Keep the six spaces at the start:

   ```yaml
         issues: write
   ```

5. Save the file, close the editor, and check the draft again:

   ```bash
   actionlint
   ```

   This time it prints nothing, which means it found no mistakes.

6. Commit the workflow file:

   ```bash
   git add .github/workflows/claude.yml
   git commit -m "Add the Claude Code workflow"
   ```

   You should see `1 file changed, 37 insertions(+)`.

7. Push it to the main branch:

   ```bash
   git push
   ```

   The last line should end with `main -> main`.

8. Open your repository on GitHub and select **Actions**. **Claude Code** is listed under **Workflows**.
9. Select **Claude Code**. You should see a link to `claude.yml` and the message `This workflow has no runs yet.` A push
   isn't one of the events the file lists, so pushing the file didn't start it.

## Clean up

Delete the GitHub repository you made. Open its **Settings**, scroll to **Danger Zone** at the bottom of the **General**
page, select **Delete this repository**, and follow the prompts. Then delete your copy of the `checkdesk` folder.
