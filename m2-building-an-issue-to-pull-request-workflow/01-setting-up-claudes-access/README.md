# Setting up Claude's access

## What this demo shows

Choose one repository for a proposed Claude GitHub App installation and read the app's permissions before authorizing the installation. Use GitHub's form to save a nonfunctional placeholder as a repository secret without showing the placeholder value, then confirm that GitHub lists the secret by name.

## What you need

- The current stable release of Google Chrome. [GitHub's supported browsers](https://docs.github.com/en/get-started/using-github/supported-browsers)
- A GitHub account. Use GitHub Free for the practice organization and the organization's private repositories, at no cost. [GitHub's plans](https://docs.github.com/en/get-started/learning-about-github/githubs-plans)
- The exercise uses a nonfunctional placeholder, so you can follow along with just your GitHub account.

## Set up

1. Use a private repository in your personal account that already has Claude installed. If Claude isn't installed on your personal account, create an empty private repository named `invoice-api`. Open the Claude GitHub App page, choose your personal account, select **Only select repositories**, and pick `invoice-api`. Read the permissions before you click **Install & Authorize**. [Claude GitHub App](https://github.com/apps/claude)
2. In your GitHub account settings, open **Organizations**, click **New organization**, and choose GitHub Free. Leave the practice organization without any GitHub Apps installed. [Create an organization](https://docs.github.com/en/organizations/collaborating-with-groups-in-organizations/creating-a-new-organization-from-scratch)
3. In the practice organization, create the three private repositories below. Leave the README, license, and .gitignore options off so each repository starts empty. [Create a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository)

   | Repository | Description |
   | --- | --- |
   | `checkdesk` | Ticket-triage service |
   | `parcel-api` | Package-delivery service API |
   | `dispatch-worker` | Background job-processing service |

## Steps

1. Open the Claude GitHub App page in Google Chrome, click **Configure**, and choose your practice organization. GitHub opens the install preview with **All repositories** selected. [Claude GitHub App](https://github.com/apps/claude)
2. Select **Only select repositories** and open **Select repositories**. Pick `checkdesk` from the three private repositories. GitHub shows `Selected 1 repository.` with `checkdesk` listed. If you authorize the install, the app gets the requested permissions for that one private repository. The app can still read public repositories.
3. Scroll down to the **Read** and **Read and write** permission groups. Check that **Read and write** includes `code`, `issues`, and `pull requests`. Stop at **Install & Authorize**, where GitHub asks you to accept the full set of permissions together, and leave the preview unsubmitted. [GitHub App installation](https://docs.github.com/en/apps/using-github-apps/installing-a-github-app-from-a-third-party)
4. Open your personal example repository (`invoice-api` if you created a new one), click **Settings**, then click **GitHub Apps** under **Integrations** in the sidebar. Claude, developed by `anthropics`, appears under **Installed GitHub Apps** with a **Configure** button.
5. Open the practice organization's `checkdesk` repository, click **Settings**, expand **Secrets and variables**, and click **Actions**. Under **Repository secrets**, GitHub should show `This repository has no secrets.` above **New repository secret**. If you see any existing repository secret, stop and leave the repository untouched.
6. Click **New repository secret** and enter `ANTHROPIC_API_KEY` in **Name**. GitHub shows what you paste in plain text. If you're sharing or recording your screen, hide the entire **Secret** field behind an opaque cover before you paste. Keep **Name** and **Add secret** visible. Paste the nonfunctional placeholder `practice-only-no-api-key` into **Secret**. [GitHub Actions secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets?tool=webui)
7. Clear the placeholder from your clipboard. Click **Add secret** and keep the cover in place until the form closes. GitHub returns to the Actions secrets page and shows `Repository secret added.`
8. Scroll down to **Repository secrets** and confirm `ANTHROPIC_API_KEY` appears with a **Last updated** time. The row confirms only that GitHub stored a value under that name. To run the workflow with API key authentication in a separate repository, include that repository in the owner's Claude GitHub App installation and store a working Claude API key there under `ANTHROPIC_API_KEY`.

## Clean up

- On the practice repository's Actions secrets page, delete `ANTHROPIC_API_KEY` only if you created that entry during the exercise. Check that **Repository secrets** shows `This repository has no secrets.` again.
- If the practice organization holds only your practice resources, delete the organization from **Settings** under **Danger zone**. GitHub deletes the organization's repositories too. [Delete an organization](https://docs.github.com/en/organizations/managing-organization-settings/deleting-an-organization-account)
- If you installed Claude on your personal account for the exercise, open your personal account's **Settings**, then **Applications**, then **Installed GitHub Apps**. Click **Configure** next to Claude and uninstall the app. If you also granted a new authorization for the exercise, revoke the new authorization in **Authorized GitHub Apps**. [Manage installed GitHub Apps](https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps)
- If you created `invoice-api` for the exercise, delete `invoice-api` from the repository's **Settings** under **Danger Zone**. [Delete a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/deleting-a-repository)
