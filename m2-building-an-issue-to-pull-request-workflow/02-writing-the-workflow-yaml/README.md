# Writing the workflow YAML

## What this demo shows

You'll write a GitHub Actions workflow that runs Claude Code when someone mentions `@claude`, and save it as a reference copy for checking a draft someone else wrote.

## What you need

- Git 2.31 or later
- Visual Studio Code 1.151 or later
- A terminal for the Git setup commands

You'll write and save the file on your own computer. You don't need a GitHub account, an Anthropic API key, or a paid service for these steps.

## Set up

1. Copy the `files/checkdesk` folder to a place you can edit.
2. Open a terminal in your copy and start a Git repository on `main`.

   ```bash
   git init -b main
   ```

   If you haven't set your Git commit name and email, set them for this repository.

   ```bash
   git config user.name "<your name>"
   ```

   ```bash
   git config user.email "<your email>"
   ```

   Add the starter files and make your first commit.

   ```bash
   git add .
   ```

   ```bash
   git commit -m "Start checkdesk"
   ```

3. Check that it has no uncommitted changes:

   ```bash
   git status
   ```

   You should see `nothing to commit, working tree clean`.

4. In Visual Studio Code, choose **File > Open Folder** and open your copy of `checkdesk`. If you're asked whether you trust the authors of the files, choose **Yes**. The Explorer should list `src`, `tests`, `pyproject.toml`, and `README.md`.

## Steps

YAML depends on its spaces, so copy each block with its indentation. Before you paste each block, look at the status bar at the bottom of Visual Studio Code. It should show `Col 1`. If it shows a higher column, press Shift-Tab until it reads `Col 1`.

### 1. Create the workflow file

GitHub reads workflow files from the `.github/workflows` folder.

1. In the Explorer, point to the `checkdesk` heading and click **New File**. An empty name box opens in the file list.
2. Type this path and press Return:

   ```text
   .github/workflows/claude.yml
   ```

Visual Studio Code makes both folders and opens the empty `claude.yml` file. If it offers to install an extension for GitHub Actions, you can close the message.

### 2. Name the workflow

```yaml
name: Claude Code
```

Press Return twice to leave a blank line. If you later put the workflow on GitHub, the Actions tab will show this name. The `claude.yml` tab now has a dot, which means you have unsaved changes.

### 3. List the events that start the workflow

```yaml
on:
  issue_comment:
    types: [created]
  pull_request_review_comment:
    types: [created]
  issues:
    types: [opened, assigned]
  pull_request_review:
    types: [submitted]
```

Press Return twice. You should see four events under `on:`, each with its own `types` line.

### 4. Run the job only for @claude

```yaml
jobs:
  claude:
    if: |
      (github.event_name == 'issue_comment' && contains(github.event.comment.body, '@claude')) ||
      (github.event_name == 'pull_request_review_comment' && contains(github.event.comment.body, '@claude')) ||
      (github.event_name == 'pull_request_review' && contains(github.event.review.body, '@claude')) ||
      (github.event_name == 'issues' && (contains(github.event.issue.body, '@claude') || contains(github.event.issue.title, '@claude')))
    runs-on: ubuntu-latest
```

Press Return once. The `if:` check looks for `@claude` in comments, reviews, and issue titles and bodies. The `runs-on` line picks an Ubuntu machine that GitHub hosts. If a line runs past the edge of the editor, choose **View > Word Wrap** to see all of it.

### 5. Set the job's permissions

```yaml
    permissions:
      contents: write
      pull-requests: write
      issues: write
      id-token: write
      actions: read
```

Press Return once. You should see five permissions under `permissions:`. Any permission you leave out is turned off for the token GitHub gives the job.

### 6. Copy the repository onto the machine

```yaml
    steps:
      - name: Checkout repository
        uses: actions/checkout@v6
        with:
          fetch-depth: 1
```

Press Return twice.

### 7. Run Claude Code

Paste the last line exactly as it is. GitHub fills in the key from the repository's secrets when the job runs, so your key never goes in the file.

```yaml
      - name: Run Claude Code
        id: claude
        uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
```

Don't press Return after this block. The last line number should be 37.

### 8. Save the workflow file

Press Command-S on macOS, or Ctrl+S on Windows or Linux. The dot on the `claude.yml` tab goes away.

Leave `claude.yml` uncommitted, as the demo does. The next time someone hands you a workflow draft, compare the draft with your reference copy.
