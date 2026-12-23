# Storing the API key secret

## What this demo shows

You'll store a Claude API key as a GitHub Actions repository secret, straight from your terminal, without the key ever
showing on screen. Then you'll see that GitHub won't show the stored key to anyone, including you.

## What you need

- Git 2.31 or later
- GitHub CLI (`gh`) 2.102 or later
- A terminal running Bash or zsh
- Google Chrome 157 or later, or another current web browser
- A GitHub account. The free plan is enough.
- A Claude Console account, and an API key you create at <https://platform.claude.com>. Anthropic charges for the tokens
  Claude reads and writes, but nothing in this demo calls Claude, so storing the key costs nothing.

## Set up

You'll make your own private copy of `checkdesk`, a small ticket-triage service, with no secrets in it yet.

1. Copy the `files/checkdesk` folder to a place you can edit, and open a terminal in your copy.

2. Sign in to GitHub. Choose **HTTPS**, and answer yes when it offers to authenticate Git:

   ```bash
   gh auth login --hostname github.com --web
   ```

3. If you've never used Git on this computer, tell it who you are:

   ```bash
   git config --global user.name "<your name>"
   git config --global user.email "<your email>"
   ```

4. Commit the files:

   ```bash
   git init --initial-branch main
   git add .
   git commit -m "Initial commit"
   ```

5. Create a private repository in your account and push the commit to it. If you still have a `checkdesk` repository from
   another demo, delete that one first:

   ```bash
   gh repo create checkdesk --private --source=. --remote=origin --push
   ```

6. Open <https://github.com/apps/claude> and install the Claude GitHub App on your own account. Choose **Only select
   repositories** and pick `checkdesk`. If you already have the app, click **Configure** instead and make sure it covers
   `checkdesk`. You can store the key without the app, so skip this if you only want to practice that part.

7. Back in your terminal, load your API key into an environment variable. Run this first line on its own, paste your key,
   and press Enter. Nothing appears as you paste, because `-s` hides it:

   ```bash
   read -rs ANTHROPIC_API_KEY
   ```

   Then make the variable available to other commands, and check that it's there:

   ```bash
   export ANTHROPIC_API_KEY
   printenv ANTHROPIC_API_KEY > /dev/null && echo "Key loaded"
   ```

   You should see `Key loaded`. Keep this terminal open, because the variable goes away when you close it.

## Steps

1. Open your repository in the browser, with your own username in the address:

   ```text
   https://github.com/<your GitHub username>/checkdesk
   ```

2. Click **Settings** at the top of the repository. If your window is narrow, it's in the **More** menu.

3. In the sidebar, under **Security and quality**, click **Secrets and variables**, then **Actions**. The **Actions secrets
   and variables** page opens.

4. Scroll down to **Repository secrets**. You should see "This repository has no secrets." Leave **New repository secret**
   alone. It opens a form that shows the key on screen as soon as you paste it.

5. Go back to the terminal in your `checkdesk` folder and send the key to GitHub:

   ```bash
   printenv ANTHROPIC_API_KEY | gh secret set ANTHROPIC_API_KEY
   ```

   You should see this line, and no key:

   ```text
   ✓ Set Actions secret ANTHROPIC_API_KEY for <your GitHub username>/checkdesk
   ```

   You may also see a notice that a newer GitHub CLI is available. You can ignore it.

6. In the browser, refresh the page. `ANTHROPIC_API_KEY` is now listed under **Repository secrets**, with the time it was
   last updated.

7. Click the pencil icon on the `ANTHROPIC_API_KEY` row. The **Update secret** page opens with an empty **Value** box. You
   can replace the key here, but you can't read the stored one.

GitHub may ask you to confirm it's you when you open one of these settings pages.

## Clean up

1. Delete the repository, which deletes the stored secret too. On GitHub, open `checkdesk`, go to **Settings**, scroll to
   **Danger Zone**, and click **Delete this repository**.
2. If you made the API key only for this demo, delete it in the Claude Console. Deleting the repository doesn't cancel the
   key.
3. If you installed the Claude GitHub App and don't use it anywhere else, open
   <https://github.com/settings/installations>, click **Configure** beside Claude, and uninstall it.
4. Remove the key from your terminal, or close the window:

   ```bash
   unset ANTHROPIC_API_KEY
   ```
