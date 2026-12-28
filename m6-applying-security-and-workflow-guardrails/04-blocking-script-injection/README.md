# Blocking script injection

## What this demo shows

You'll stop GitHub issue comments from changing the shell command that logs each comment in GitHub Actions by passing comment text through a step environment variable. After updating the workflow, an ordinary comment with quotation marks and a question mark prints as plain text in the Actions log, and the `Run Claude Code` step stays skipped when the comment leaves out `@claude`.

## What you need

- Git 2.31 or later, to commit and push the starter files to GitHub.
- Google Chrome, or another modern web browser, to edit the workflow and inspect GitHub Actions on github.com.
- A GitHub account with GitHub Actions available. Creating a private repository is free. GitHub Actions includes free monthly minutes on private repositories, and GitHub charges for usage past that allowance. Because the test comment leaves out `@claude`, GitHub Actions skips the `Run Claude Code` step, so you don't need an Anthropic API key or any paid AI service.

## Set up

The starter project lives in `files/parcel-api` and holds four files: `README.md`, `package.json`, `src/routes/shipments.ts`, and `.github/workflows/claude.yml`.

1. On GitHub, create a new **private** repository named `parcel-api` under `<your GitHub username>`:
   - Description: `Package-delivery service: shipment tracking and delivery status.`
   - Visibility: Private
   - Do not initialize the repository with a README, `.gitignore`, or license, so the repository starts empty.
   - After creating the repository, keep **Issues** turned on under **Settings > General > Features** (you can turn **Wikis** and **Projects** off).
   - Confirm GitHub Actions is allowed under **Settings > Actions > General**.

2. Copy the `files/parcel-api` folder to a location where you can edit files. Make sure your copy includes the hidden `.github` folder.

3. Open a terminal in your copied `parcel-api` folder, commit the starter files on `main`, and push the commit to your new repository:

   ```bash
   git init -b main
   git add -A
   git commit -m "Add the parcel-api starter files"
   git remote add origin https://github.com/<your GitHub username>/parcel-api.git
   git push -u origin main
   ```

   Pushing `.github/workflows/claude.yml` over HTTPS requires workflow write permission on your GitHub credentials (the `workflow` scope on a classic personal access token, or read and write access to **Contents** and **Workflows** on a fine-grained personal access token).

4. In your `parcel-api` repository on GitHub, open the **Issues** tab and create issue #1 with the title and body below. Leave issue #1 open with no comments:
   - Title: `Tracking page shows the delivery date in UTC`
   - Body: `Customers in Chicago see tomorrow's date on the tracking page for parcels arriving tonight. The date should use the delivery address's time zone.`

5. Open the **Actions** tab and confirm zero workflow runs appear (`There are no workflow runs yet.`).

## Steps

1. Open `.github/workflows/claude.yml` on the `main` branch on GitHub.

   You should see the 21-line `Claude Code` workflow with `permissions:` set to `contents: read`, the `Check out the repository` step, the `Log the comment` step with `run: echo "${{ github.event.comment.body }}"` on line 17, and the `Run Claude Code` step guarded by `if: contains(github.event.comment.body, '@claude')`.

2. Click the pencil icon (**Edit this file**) to open `.github/workflows/claude.yml` in the GitHub web editor.

3. Select `run: echo "${{ github.event.comment.body }}"` on line 17 without selecting the eight leading spaces, and replace the selected text with:

   ```yaml
   run: echo "$COMMENT_BODY"
   ```

   Line 17 now reads `run: echo "$COMMENT_BODY"` at the same eight-space indentation, and **Commit changes...** turns solid green.

4. Press Return to open line 18 directly beneath `run:` at the same eight-space indentation, and enter:

   ```yaml
   env:
   ```

   Line 18 aligns directly beneath `run:`. If you press Return before adding a nested key, the editor marks `env:` with a small red warning triangle until you add line 19.

5. Press Return, type two spaces, and enter line 19 nested under `env:`:

   ```yaml
   COMMENT_BODY: ${{ github.event.comment.body }}
   ```

   Lines 17 through 19 now show `run: echo "$COMMENT_BODY"` and `env:` aligned at eight spaces, with `COMMENT_BODY: ${{ github.event.comment.body }}` indented two spaces under `env:`.

6. Click **Commit changes...**. Confirm **Commit directly to the main branch** is selected, keep the suggested commit message (or enter your own commit message if GitHub doesn't suggest one), and click **Commit changes** in the dialog.

   GitHub returns to the `.github/workflows/claude.yml` file view on `main` showing your new commit above the 23-line workflow file.

7. Open issue #1 (`Tracking page shows the delivery date in UTC`), click inside the **Add a comment** box, enter the comment below, and click **Comment**:

   ```text
   Could we change "Tracking details" to "Shipment details"?
   ```

   The comment posts under issue #1 with both pairs of quotation marks and the question mark intact, and the comment box clears.

8. Open the **Actions** tab and wait without reloading. The page shows **Auto-refresh: 30s** and refreshes automatically, usually within a minute.

   You should see **Claude Code #1: Issue comment** with a green check mark.

9. Click **Claude Code #1: Issue comment**.

   The run summary opens showing **Status** `Success`, your new commit SHA, and `claude` under **All jobs**.

10. Click `claude` under **All jobs**.

    The job steps list shows `Set up job`, `Check out the repository`, `Log the comment`, `Post Check out the repository`, and `Complete job` marked succeeded, and `Run Claude Code` marked skipped.

11. Click **Log the comment**.

    The step expands to show `Run echo "$COMMENT_BODY"` and the output line `Could we change "Tracking details" to "Shipment details"?` with both pairs of quotation marks and the question mark intact. `Run Claude Code` stays skipped below the logging step.

## Clean up

1. In your `parcel-api` repository on GitHub, open **Settings**.
2. Scroll to **Danger Zone** at the bottom of the **General** page and click **Delete this repository**.
3. Follow GitHub's confirmation prompts, entering `<your GitHub username>/parcel-api` when asked, to permanently delete the repository.
4. Remove your local copy of `parcel-api` if you don't want to keep the folder on your computer.
