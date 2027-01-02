# Adding a coding agent to GitHub Actions

## What this demo shows

You'll write a GitHub Actions workflow file that starts Claude Code when someone mentions `@claude`, and save the file locally, uncommitted, so you can check the workflow before committing the file to `main`.

## What you need

- Git 2.31 or later
- Visual Studio Code 1.151 or later
- A terminal for the Git setup commands

You'll write and save the file on your own computer. You don't need a GitHub account, an Anthropic API key, or a paid service to complete these steps.

## Set up

1. Copy the `files/checkdesk` folder to a place you can edit.
2. Open a terminal in your copy and start a Git repository on `main`:

   ```bash
   git init -b main
   ```

   If you haven't set a Git commit name and email, set them for this repository:

   ```bash
   git config user.name "<your name>"
   ```

   ```bash
   git config user.email "<your email>"
   ```

   Stage the starter files and make your first commit:

   ```bash
   git add .
   ```

   ```bash
   git commit -m "Start checkdesk"
   ```

3. Check that your repository has no uncommitted changes:

   ```bash
   git status
   ```

   You should see `nothing to commit, working tree clean`.

4. In Visual Studio Code, choose **File > Open Folder** and open your copy of `checkdesk`. If Visual Studio Code asks whether you trust the authors of the files, choose to trust the folder. The Explorer should list `src`, `tests`, `pyproject.toml`, and `README.md`, with no `.github` folder.

## Steps

YAML depends on its spaces, so copy each block with its exact indentation. Before you paste a block, check the bottom status bar in Visual Studio Code: the cursor position should show `Col 1`. If the cursor sits further right, press Shift-Tab until the status bar reads `Col 1`.

### 1. Create the workflow file

GitHub reads workflow files from the `.github/workflows` folder.

1. In the Explorer, point to the `checkdesk` heading and click **New File**. An empty name box opens in the file list.
2. Type this path and press Return:

   ```text
   .github/workflows/claude.yml
   ```

Visual Studio Code creates both folders and opens the empty `claude.yml` file. If Visual Studio Code offers to install a GitHub Actions extension, you can close the message.

### 2. Name the workflow

```yaml
name: Claude Code
```

Press Return twice to leave a blank line. GitHub lists workflow runs under this display name. The `claude.yml` tab now shows a dot marking unsaved changes.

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

Press Return twice. You should see four events under `on:`, each with its own indented `types` line.

### 4. Run the job only for `@claude`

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

Press Return once. The `if:` condition checks for `@claude` in comments, reviews, and issue titles and bodies before starting the Ubuntu runner listed on `runs-on`. If a line runs past the edge of the editor, choose **View > Word Wrap** to see the full line.

### 5. Set the job's permissions

```yaml
    permissions:
      contents: write
      pull-requests: write
      issues: write
      id-token: write
      actions: read
```

Press Return once. You should see five scopes under `permissions:`. Listing explicit permissions turns off every unlisted scope for GitHub's built-in job token.

### 6. Copy the repository onto the runner

```yaml
    steps:
      - name: Checkout repository
        uses: actions/checkout@v6
        with:
          fetch-depth: 1
```

Press Return twice. You should see the checkout step below `permissions:`, with `fetch-depth: 1` fetching only the latest commit.

### 7. Run Claude Code

Paste the last line exactly as written. When the workflow runs on GitHub, GitHub reads the API key from the `ANTHROPIC_API_KEY` repository secret, keeping the key out of the file.

```yaml
      - name: Run Claude Code
        id: claude
        uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
```

Don't press Return after this block. Before saving, the last line number should be 37, and the `claude.yml` tab should still show the unsaved dot.

### 8. Save the workflow file

Press Command-S on macOS, or Ctrl+S on Windows or Linux. The unsaved dot disappears from the `claude.yml` tab. (If `files.insertFinalNewline` is turned on in Visual Studio Code, line 38 appears as an empty final line.)

Leave `claude.yml` uncommitted on `main`, as the demo does. Your workflow file is now ready to check for typos before committing the file to `main`.
