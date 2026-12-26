# Setting up Claude's access

## What this demo shows

Choose one private repository for the Claude GitHub App and read the permissions GitHub would grant before you approve the install. Then use GitHub's form to store a Claude API key as an Actions repository secret.

## What you need

- Google Chrome 157 or later.
- A GitHub account. GitHub Free covers the practice organization and its private repositories. [GitHub Free](https://docs.github.com/en/repositories/creating-and-managing-repositories/about-repositories)
- A Claude Console account with permission to create an API key. Claude API calls can cost money based on input and output tokens. This exercise makes no API calls. [Claude API pricing](https://platform.claude.com/docs/en/about-claude/pricing)

## Set up

1. Create an empty private repository named `invoice-api` under your personal account. Open the Claude GitHub App page, choose your personal account, select **Only select repositories**, pick `invoice-api`, review the permissions, and click **Install & Authorize**. If Claude already serves another private personal repository, use that as your installed example. [Claude GitHub App](https://github.com/apps/claude)
2. Create a new free GitHub organization just for this exercise. In it, create three empty private repositories. Leave the README, license, and .gitignore options off.

   | Repository | Description |
   | --- | --- |
   | `dispatch-worker` | Background job-processing service |
   | `parcel-api` | Package-delivery service API |
   | `checkdesk` | Ticket-triage service |

3. In the Claude Console, create a key for this exercise. Keep the Console page open so you can copy the key when GitHub asks for it. [API keys](https://platform.claude.com/keys/api-keys)

## Steps

1. On the Claude GitHub App page, click **Configure** and choose your practice organization. The installation preview opens with **All repositories** selected.
2. Choose **Only select repositories**, click **Select repositories**, and pick `checkdesk` from the three private repositories. GitHub shows one selected repository.
3. Scroll to the read and read-and-write permissions. Find code, issues, and pull requests. Stop at **Install & Authorize** and leave the preview unsubmitted. [GitHub App installation](https://docs.github.com/en/apps/using-github-apps/installing-a-github-app-from-a-third-party)
4. In your personal example repository, open **Settings → GitHub Apps**. Claude appears under **Installed GitHub Apps**.
5. In `checkdesk`, open **Settings → Secrets and variables → Actions**. The **Repository secrets** list is empty.
6. Click **New repository secret**. Enter `ANTHROPIC_API_KEY` in **Name** and paste your key into **Secret**. If you're sharing or recording your screen, pause before pasting. Wait until the secret form closes and you've cleared the key from your clipboard before you resume. [GitHub Actions secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets?tool=webui)
7. Click **Add secret**. GitHub confirms the save and lists `ANTHROPIC_API_KEY` by name. Clear the copied key from your clipboard.

## Clean up

- Delete the practice organization from **Settings → Danger zone** to remove its three repositories and the secret. [Delete an organization](https://docs.github.com/en/organizations/managing-organization-settings/deleting-an-organization-account)
- If you installed Claude for the exercise, uninstall it in your personal **Settings → Applications → Installed GitHub Apps**. [Manage installed GitHub Apps](https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps)
- If you created the personal repository for the exercise, delete it from its **Settings → Danger Zone**.
- Delete the exercise key in the Claude Console. [API keys](https://platform.claude.com/keys/api-keys)
