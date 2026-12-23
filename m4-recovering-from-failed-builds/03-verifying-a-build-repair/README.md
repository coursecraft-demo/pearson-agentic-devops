# Verifying a build repair

## What this demo shows

You'll check a coding agent's build repair before you merge it: find a stray edit, confirm a changed test is still as
strict as before, and catch broken code that the pull request's checks missed. Then you'll undo the stray edit.

## What you need

- Git 2.31 or later, with your name and email set
- GitHub CLI (`gh`) 2.102 or later
- Python 3.11 or later
- pytest 9.2 or later, which you install during setup
- A GitHub account

There's nothing to pay for. GitHub Actions is free on its standard runners in a public repository, and you'll make a
public one. You don't need a Claude account, because the agent's two repair commits come with these files.

The commands are for a macOS or Linux terminal. On Windows, run them in Windows Subsystem for Linux (WSL).

## Set up

The `files` folder holds four copies of the same project, `parcel-api`, a small package-tracking service:

- `files/parcel-api`: the `main` branch.
- `files/rate-update`: the pull request's first commit, which raises the shipping rates and fails a check.
- `files/repair-attempt-1`: the agent's first repair commit.
- `files/repair-attempt-2`: the agent's second repair commit, which gets the checks passing.

You'll turn them into a GitHub repository with an open pull request.

1. Copy the whole `files` folder to a place you can edit, and open a terminal in your copy of `files/parcel-api`.

2. Install pytest in a virtual environment outside the project. Keep using this terminal, because the environment is
   active only here:

   ```bash
   python3 -m venv ~/parcel-api-venv
   source ~/parcel-api-venv/bin/activate
   python -m pip install "pytest>=9.2,<10"
   ```

3. Sign in to GitHub. The `workflow` permission lets you push the project's GitHub Actions workflows:

   ```bash
   gh auth login --hostname github.com --git-protocol https --web --scopes workflow
   ```

   If it asks whether to authenticate Git with your GitHub credentials, answer yes.

4. Commit the project and push it to a new public repository on your account:

   ```bash
   git init --initial-branch main
   git add --all
   git commit -m "Initial parcel-api service"
   gh repo create parcel-api-repair-verify --public --source . --remote origin --push
   ```

5. Push the rate update on its own branch, and open the pull request:

   ```bash
   git switch --create shipping-rates-2027
   cp ../rate-update/src/parcel/rates.py src/parcel/rates.py
   git commit -am "Update ground shipping rates for 2027"
   git push --set-upstream origin shipping-rates-2027
   gh pr create --base main --head shipping-rates-2027 --title "Update ground shipping rates for 2027" --body "Updates ground shipping rates and per-pound pricing for 2027."
   ```

   The link it prints ends in `/pull/1`. The demo's pull request is number 18, so wherever the video says 18, you use 1.

6. Push the agent's two repair commits:

   ```bash
   cp ../repair-attempt-1/src/parcel/zones.py src/parcel/zones.py
   git commit -am "Repair attempt for #1"
   git push
   cp ../repair-attempt-2/src/parcel/rates.py src/parcel/rates.py
   cp ../repair-attempt-2/tests/integration/test_rates.py tests/integration/test_rates.py
   git commit -am "Repair attempt for #1"
   git push
   ```

7. Wait for the checks on the last commit to finish. If you see `no checks reported`, wait a few seconds and run it again:

   ```bash
   gh pr checks 1 --watch
   ```

8. Go back to `main` and delete your local copy of the branch, so you start where the demo does:

   ```bash
   git switch main
   git branch -D shipping-rates-2027
   ```

## Steps

If Git opens a result in a scrolling view, press `q` to get your prompt back.

1. List the pull request's checks:

   ```bash
   gh pr checks 1
   ```

   You should see `All checks were successful`, with `CI/integration` and `CI/unit` both passing.

2. Switch to the pull request's branch:

   ```bash
   gh pr checkout 1
   ```

   You should see `Switched to a new branch 'shipping-rates-2027'`.

3. List the files the branch changes compared with `main`:

   ```bash
   git diff --stat origin/main...HEAD
   ```

   You should see three files: `src/parcel/rates.py`, `src/parcel/zones.py` and `tests/integration/test_rates.py`. The
   zones file has nothing to do with shipping rates.

4. See what changed in the zones file:

   ```bash
   git diff origin/main...HEAD -- src/parcel/zones.py
   ```

   You should see one changed line: `DEFAULT_ZONE` went from `"central"` to `"west"`.

5. Find the commit the edit came from:

   ```bash
   git log origin/main..HEAD --oneline -- src/parcel/zones.py
   ```

   You should see one commit, titled `Repair attempt for #1`.

6. Read the pricing code's changes:

   ```bash
   git diff origin/main...HEAD -- src/parcel/rates.py
   ```

   You should see higher rates, prices rounded to the cent, and the `ROUND_HALF_UP` import the rounding needs. Every
   change is about pricing.

7. Check whether a repair weakened the pricing test:

   ```bash
   git diff origin/main...HEAD -- tests/integration/test_rates.py
   ```

   You should see only two expected prices change, `"6.70"` to `"7.25"` and `"13.85"` to `"14.70"`. Both lines still use
   `==`, so the test still checks for an exact price.

8. Run every test, including the one in `tests/contract` that the pull request's checks skip:

   ```bash
   pytest
   ```

   You should see `1 failed, 10 passed`. The failure is `test_unmatched_zip_uses_default_label_zone`, with
   `assert 'west' == 'central'`. It protects a separate service that prints the zone on shipping labels.

9. Undo the stray edit by restoring the zones file from `main`:

   ```bash
   git restore --source origin/main -- src/parcel/zones.py
   ```

   Git prints nothing when the restore works.

10. Commit the restored file:

    ```bash
    git commit -am "Revert stray zone change from repair attempt"
    ```

    You should see `1 file changed, 1 insertion(+), 1 deletion(-)`.

11. Push the commit to the pull request:

    ```bash
    git push
    ```

    The last line should show `shipping-rates-2027 -> shipping-rates-2027`.

12. Run every test again:

    ```bash
    pytest
    ```

    You should see `11 passed`.

## Clean up

Delete the GitHub repository, which also removes the pull request and stops the workflow that runs every night. The first
command gives `gh` permission to delete repositories:

```bash
gh auth refresh --hostname github.com --scopes delete_repo
gh repo delete <your GitHub username>/parcel-api-repair-verify
```

Then remove the virtual environment from your computer:

```bash
deactivate
rm -rf ~/parcel-api-venv
```
