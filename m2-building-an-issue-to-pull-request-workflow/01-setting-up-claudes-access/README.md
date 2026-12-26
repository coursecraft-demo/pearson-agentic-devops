# Setting up Claude's access

## What this demo shows

You'll choose one private repository for the Claude GitHub App and read the app's permissions before you agree to them.
Then you'll store a Claude API key as a GitHub repository secret without the key ever showing on your screen.

## What you need

- Google Chrome 157 or later, or another current web browser
- Git 2.31 or later
- GitHub CLI (`gh`) 2.102 or later
- A terminal running zsh or Bash. On Windows, use Windows Subsystem for Linux.
- A GitHub account. GitHub's free plan covers the organization and the private repositories, and the Claude GitHub App is
  free to install.
- A Claude Console account and an API key. Anthropic charges for the tokens Claude reads and writes when something uses the
  key. Nothing in this demo uses it, so storing it adds no charge.

## Set up

### 1. Make a repository that already has Claude

1. Go to <https://github.com/new>. Choose your own account as the owner, name the repository `invoice-api`, make it
   **Private**, and create it. It can stay empty.
2. Open <https://github.com/apps/claude> and start installing the app. If GitHub asks where to install Claude, choose your
   own account.
3. Choose **Only select repositories**, pick `invoice-api`, and click **Install & Authorize**. GitHub may ask you to
   confirm it's you. It then sends you on to claude.ai, and you can close that page.

If Claude is already on your account, the button says **Configure** instead. Click it, choose your account, and make sure
`invoice-api` is one of the repositories Claude can use.

### 2. Make an organization without Claude

1. Go to <https://github.com/settings/organizations> and click **New organization**. Pick the free plan, give the
   organization any name that's available, and follow the prompts. You don't need to invite anyone.
2. Go to <https://github.com/new> again and make these three repositories. For each one, choose your new organization as the
   owner and make the repository **Private**. Leave them empty.

   | Repository name | Description |
   |---|---|
   | `dispatch-worker` | Background job-processing service |
   | `parcel-api` | Package-delivery service API |
   | `checkdesk` | Ticket-triage service |

### 3. Get your terminal ready

1. Sign in to GitHub with the account that owns the organization:

   ```bash
   gh auth login --hostname github.com --git-protocol https --web
   ```

2. Clone `checkdesk` and move into the folder. Git warns you that the repository is empty, which is what you want here.

   ```bash
   gh repo clone <your organization>/checkdesk
   cd checkdesk
   ```

3. In the Claude Console, open the API keys page at <https://platform.claude.com/keys/api-keys>, create a key, and copy it.
   The Console shows the full key only once.

4. Put the key in an environment variable. Run this command, paste the key, and press Return. Nothing appears when you
   paste, and the key stays out of your terminal history.

   ```bash
   read -rs ANTHROPIC_API_KEY && export ANTHROPIC_API_KEY
   ```

   Keep this terminal open. The variable is gone once you close it.

## Steps

1. Open the Claude app's page:

   ```text
   https://github.com/apps/claude
   ```

   The button says **Configure**, because your own account already has Claude.

2. Click **Configure**. You should see **Install Claude**, with your account and your organization listed under "Where do
   you want to install Claude?"

3. Click your organization. The **Install & Authorize Claude** page opens with **All repositories** already selected. That
   choice covers every repository the organization has now and any it adds later.

4. Click **Only select repositories**. A **Select repositories** button appears. The note above it says the app can also
   read public repositories.

5. Click **Select repositories**. You should see all three of your private repositories.

6. Click `checkdesk`. The list closes, and the page says "Selected 1 repository." with `checkdesk` under it.

7. Scroll down and read the permissions:

   - The **Read** line covers what Claude can only look at.
   - The **Read and write** line covers what Claude can change. Find code, issues, and pull requests in it. Those let Claude
     push a fix, comment on an issue, and open a pull request.

   Stop there. Don't click **Install & Authorize**, which would accept all of those permissions and install the app.

8. Open the GitHub Apps page in your `invoice-api` repository's settings:

   ```text
   https://github.com/<your GitHub username>/invoice-api/settings/installations
   ```

   You should see Claude under **Installed GitHub Apps**, with a **Configure** button. This is what a finished install looks
   like.

9. Open the Actions secrets page in your `checkdesk` repository's settings:

   ```text
   https://github.com/<your organization>/checkdesk/settings/secrets/actions
   ```

   Under **Repository secrets**, you should see "This repository has no secrets." Leave **New repository secret** alone. Its
   form shows whatever you type, so you'll send the key from your terminal instead.

10. Back in your terminal, in the `checkdesk` folder, store the key as a repository secret:

    ```bash
    printenv ANTHROPIC_API_KEY | gh secret set ANTHROPIC_API_KEY
    ```

    You should see this line, and no key:

    ```text
    ✓ Set Actions secret ANTHROPIC_API_KEY for <your organization>/checkdesk
    ```

11. Go back to the secrets page and refresh it. `ANTHROPIC_API_KEY` is now listed under **Repository secrets**, with the time
    it was last updated.

12. Click the pencil icon beside `ANTHROPIC_API_KEY`. The **Update secret** page opens with an empty **Value** box. You can
    replace the key here, but GitHub won't show you the one you stored. Leave the page without saving.

## Clean up

1. Delete the organization, which deletes its three repositories and the stored secret too. Open
   <https://github.com/settings/organizations>, click **Settings** next to the organization, and click **Delete this
   organization** in the "Danger zone" section.
2. If you installed Claude only for this demo, open <https://github.com/settings/installations>, click **Configure** next to
   Claude, and uninstall it. Then open the **Authorized GitHub Apps** tab and click **Revoke** next to Claude if it's listed.
   If you use Claude in other repositories, skip this step.
3. Delete `invoice-api`. Open the repository, go to **Settings**, scroll to **Danger Zone**, and click
   **Delete this repository**.
4. If you made the API key only for this demo, delete it on the Claude Console's API keys page. Deleting the GitHub secret
   doesn't cancel the key.
5. Close the terminal, which clears the key from its memory, and delete your copy of the `checkdesk` folder.
