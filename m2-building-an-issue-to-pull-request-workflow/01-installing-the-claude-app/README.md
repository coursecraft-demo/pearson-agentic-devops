# Installing the Claude app

## What this demo shows

You'll start installing the Claude GitHub App, limit it to one private repository, and read what the app is asking to do
before you agree to anything. Then you'll look at a repository where Claude is already installed.

## What you need

- Google Chrome 157 or later, or another current web browser
- A GitHub account

This costs nothing. GitHub's free plan covers the organization and the private repositories, and installing the app is free.
You don't need an API key, because Claude never runs here.

## Set up

You'll make two places on GitHub: a repository in your own account that has Claude, and an organization that doesn't.

### 1. Make a repository that already has Claude

1. Go to <https://github.com/new>. Choose your own account as the owner, name the repository `invoice-api`, make it
   **Private**, and create it. It can stay empty.
2. Open <https://github.com/apps/claude> and start installing the app. If GitHub asks where to install Claude, choose your
   own account.
3. Choose **Only select repositories**, pick `invoice-api`, and click **Install & Authorize**. GitHub may ask you to
   confirm it's you. It then sends you on to claude.ai, and you can close that page.
4. In `invoice-api`, go to **Settings**, then click **GitHub Apps** under **Integrations**. You should see Claude listed.

If Claude is already on your account, the button says **Configure** instead. Click it, choose your account, and make sure
`invoice-api` is one of the repositories Claude can use.

### 2. Make an organization without Claude

1. Go to <https://github.com/settings/organizations> and click **New organization**. Pick the free plan, give the
   organization any name that's available, and follow the prompts. You don't need to invite anyone.
2. Go to <https://github.com/new> again and make these three repositories. For each one, choose your new organization as the
   owner and make the repository **Private**. They can stay empty too.

   | Repository name | Description |
   |---|---|
   | `dispatch-worker` | Background job-processing service |
   | `parcel-api` | Package-delivery service API |
   | `checkdesk` | Ticket-triage service |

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

8. Open the GitHub Apps page in your `invoice-api` repository's settings, with your own username in the address:

   ```text
   https://github.com/<your GitHub username>/invoice-api/settings/installations
   ```

   You should see Claude under **Installed GitHub Apps**, with a **Configure** button. The same page for `checkdesk` would
   look like this if you'd finished the install.

## Clean up

1. Delete the organization, which deletes its three repositories too. Open
   <https://github.com/settings/organizations>, click **Settings** next to the organization, and click **Delete this
   organization** in the "Danger zone" section.
2. If you installed Claude only for this demo, open <https://github.com/settings/installations>, click **Configure** next to
   Claude, and uninstall it. Then open the **Authorized GitHub Apps** tab and click **Revoke** next to Claude if it's listed.
   If you use Claude in other repositories, skip this step.
3. Delete `invoice-api`. Open the repository, go to **Settings**, scroll to **Danger Zone**, and click
   **Delete this repository**.
