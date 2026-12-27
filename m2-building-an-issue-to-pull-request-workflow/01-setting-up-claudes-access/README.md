# Setting up Claude's access

## What this demo shows

Choose one repository for a proposed Claude GitHub App installation and read the permissions GitHub would grant. Save a practice value as a GitHub Actions repository secret while keeping the value out of view.

## What you need

- The current stable release of Google Chrome. [GitHub's supported browsers](https://docs.github.com/en/get-started/using-github/supported-browsers)
- A GitHub account. Use GitHub Free for the practice organization and its private repositories. The exercise costs nothing. [GitHub's plans](https://docs.github.com/en/get-started/learning-about-github/githubs-plans)

## Set up

1. Use a private repository in your personal account that already has Claude installed. If Claude is new to your personal account, create an empty private repository named `invoice-api`. Open the Claude GitHub App page, choose your personal account, select **Only select repositories**, and pick `invoice-api`. Read the permissions before you click **Install & Authorize**. [Claude GitHub App](https://github.com/apps/claude)
2. In your GitHub account settings, open **Organizations**, click **New organization**, and choose GitHub Free. Leave the practice organization without any GitHub Apps installed. [Create an organization](https://docs.github.com/en/organizations/collaborating-with-groups-in-organizations/creating-a-new-organization-from-scratch)
3. In the practice organization, create the three private repositories below. Leave the README, license, and .gitignore options off so each repository starts empty. [Create a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository)

   | Repository | Description |
   | --- | --- |
   | `checkdesk` | Ticket-triage service |
   | `parcel-api` | Package-delivery service API |
   | `dispatch-worker` | Background job-processing service |

## Steps

1. On the Claude GitHub App page, click **Configure** and choose your practice organization. The installation preview opens with **All repositories** selected.
2. Choose **Only select repositories**, click **Select repositories**, and pick `checkdesk`. GitHub shows one selected repository.
3. Scroll to the read and read-and-write permissions. Find code, issues, and pull requests. Stop at **Install & Authorize** and leave the preview unsubmitted. [GitHub App installation](https://docs.github.com/en/apps/using-github-apps/installing-a-github-app-from-a-third-party)
4. In your personal example repository, open **Settings**, then **GitHub Apps**. Claude appears under **Installed GitHub Apps**.
5. In the practice organization's `checkdesk` repository, open **Settings**, then **Secrets and variables**, then **Actions**. The **Repository secrets** list should be empty. If you see an existing secret, stop and leave the repository alone.
6. Click **New repository secret** and enter `ANTHROPIC_API_KEY` in **Name**. If you're sharing or recording your screen, pause now. Paste the nonfunctional value `practice-only-no-api-key` into **Secret**. [GitHub Actions secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets?tool=webui)
7. Click **Add secret**. Wait for the form to close and clear the placeholder from your clipboard before you resume sharing or recording. Find `ANTHROPIC_API_KEY` under **Repository secrets**. The row only confirms that GitHub stored a value under that name. To run the Claude Code Action with a Claude API key, you'll need the Claude GitHub App installed in your workflow's repository and a working key saved there under the same name.

## Clean up

- In the practice `checkdesk` repository, remove `ANTHROPIC_API_KEY` only if you added it during the exercise. Check that the **Repository secrets** list is empty.
- If the organization holds only your practice resources, delete it from **Settings** under **Danger zone**. GitHub deletes its repositories too. [Delete an organization](https://docs.github.com/en/organizations/managing-organization-settings/deleting-an-organization-account)
- If you installed Claude on your personal account for the exercise, open your account's **Settings**, then **Applications**, then **Installed GitHub Apps**. Click **Configure** next to Claude and uninstall it. If you also granted a new authorization for the exercise, revoke that authorization in **Authorized GitHub Apps**. [Manage installed GitHub Apps](https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps)
- If you created `invoice-api` for the exercise, delete it from its repository **Settings** under **Danger Zone**. [Delete a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/deleting-a-repository)
