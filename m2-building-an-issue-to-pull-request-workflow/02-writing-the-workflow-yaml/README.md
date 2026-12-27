# Writing the workflow YAML

## What this demo shows

You'll write a GitHub Actions workflow that runs Claude Code when someone mentions `@claude`. Keep your saved copy as a reference for checking your teammate's draft.

## What you need

- Git 2.31 or later
- A terminal with a `nano` command that supports `-w`, such as UW Pico 5.09 in macOS Terminal.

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

## Steps

YAML depends on its spaces, so copy each block with its indentation and paste it at the left edge of the editor.

### 1. Create the workflows folder

GitHub reads workflow files from this folder:

```bash
mkdir -p .github/workflows
```

Nothing prints, and your prompt comes back.

### 2. Open a new workflow file

```bash
nano -w .github/workflows/claude.yml
```

The editor opens on an empty file. The `-w` option keeps nano from wrapping long lines.

### 3. Name the workflow

```yaml
name: Claude Code
```

Press Return twice to leave a blank line. If you later put the workflow on GitHub, the Actions tab will show this name.

### 4. List the events that start the workflow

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

### 5. Run the job only for @claude

```yaml
jobs:
  claude:
    if: |
      (github.event_name == 'issue_comment' && contains(github.event.comment.body, '@claude')) ||
      (github.event_name == 'pull_request_review_comment' && contains(github.event.comment.body, '@claude')) ||
      (github.event_name == 'pull_request_review' && contains(github.event.review.body, '@claude')) ||
      (github.event_name == 'issues' && (contains(github.event.issue.body, '@claude') || contains(github.event.issue.title, '@claude')))
```

Press Return once. A line that's wider than your window looks cut off at the edge, but the whole line is in the file.

### 6. Choose the machine and the permissions

```yaml
    runs-on: ubuntu-latest
    permissions:
      contents: write
      pull-requests: write
      issues: write
      id-token: write
      actions: read
```

Press Return once. You should see five permissions under `permissions:`. Any permission you leave out is turned off for the token GitHub gives the job.

### 7. Copy the repository onto the machine

```yaml
    steps:
      - name: Checkout repository
        uses: actions/checkout@v6
        with:
          fetch-depth: 1
```

Press Return twice. The editor scrolls when the file is taller than your window.

### 8. Run Claude Code

Paste the last line exactly as it is. GitHub fills in the key from the repository's secrets when the job runs, so your key never goes in the file.

```yaml
      - name: Run Claude Code
        id: claude
        uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
```

Don't press Return after this block.

### 9. Save the workflow file

1. Press Control-O. The editor asks for the file name and shows `.github/workflows/claude.yml`.
2. Press Return. You should see `Wrote 37 lines`, and the Modified label should clear.

Leave your copy of `claude.yml` local and uncommitted so you can compare it with your teammate's draft.
