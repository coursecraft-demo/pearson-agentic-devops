# Timing a manual baseline

## What this demo shows

You'll update one Python package by hand in a small billing service and time the whole job, from reading the GitHub issue to a tested commit. You'll finish with a file that shows how long each part took, so you have real numbers to compare with a coding agent doing the same task.

## What you need

- A Mac or Linux computer. On Windows, use Windows Subsystem for Linux (WSL), because the stopwatch script doesn't run in PowerShell or Command Prompt.
- Python 3.12 or later
- Git 2.31 or later
- GitHub CLI (`gh`) 2.3 or later
- The `nano` text editor, which comes with macOS and most Linux distributions
- A GitHub account

A free GitHub account is enough, and nothing in this demo costs money.

## Set up

1. Open a terminal in the folder you downloaded, the one that holds this README. Copy the project and the stopwatch script to your home folder:

   ```bash
   cp -R files/billing-api ~/billing-api
   cp files/stopwatch.py ~/stopwatch.py
   ```

2. Sign in to GitHub. Choose GitHub.com, then HTTPS, and say yes when `gh` offers to sign Git in too:

   ```bash
   gh auth login
   ```

3. Turn the project into a Git repository with one commit on `main`:

   ```bash
   cd ~/billing-api
   git init -b main
   git add .
   git commit -m "Add the billing-api service"
   ```

   If Git asks who you are, run these two commands with your own details, then run the commit again:

   ```bash
   git config user.name "<your name>"
   git config user.email "<your email>"
   ```

4. Create the repository on GitHub and push `main` to it:

   ```bash
   gh repo create billing-api --private --source=. --push
   ```

   If you already have a repository called `billing-api`, use another name here and in the cleanup step.

5. Create the issue you'll work from:

   ```bash
   gh issue create --title "Update pytest to 9.2.0" --body-file - <<'EOF'
   ## Goal

   Update pytest, the test runner in `requirements.txt`, from 9.1.1 to 9.2.0.

   ## File to change

   `requirements.txt`

   ## Done when

   `pytest` passes with the new version installed.
   EOF
   ```

   The link it prints should end in `/issues/1`.

6. Create a Python virtual environment and install the versions the project uses today:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

   The last line should include `pytest-9.1.1`. Keep this terminal window open. It's your work window.

7. Open a second terminal window and start the stopwatch script there:

   ```bash
   python3 ~/stopwatch.py
   ```

   You should see `Press Return to start.` Leave it waiting.

## Steps

The stopwatch times four parts of the job: reading the issue, making the change, running the tests, and committing.

1. In the stopwatch window, press Return. The total and `Lap 1` start counting.

2. In the work window, read the issue:

   ```bash
   gh issue view 1
   ```

   You should see which package to update, which file to change, and what has to pass.

3. In the stopwatch window, press Return. Your time for reading the issue freezes, and `Lap 2` starts timing the change.

4. In the work window, pull the latest code:

   ```bash
   git pull
   ```

   You should see `Already up to date.`

5. Create a branch for the update:

   ```bash
   git switch -c update-pytest
   ```

   You should see `Switched to a new branch 'update-pytest'`.

6. Open the file that lists the packages the service needs:

   ```bash
   nano requirements.txt
   ```

   Press the Down arrow to reach the `pytest==9.1.1` line, press Control-K to cut it, and type this line in its place:

   ```text
   pytest==9.2.0
   ```

   Press Control-O and then Return to save, and Control-X to close the editor.

7. Install the new version:

   ```bash
   pip install -r requirements.txt
   ```

   The output should end with `Successfully installed pytest-9.2.0`.

8. In the stopwatch window, press Return. `Lap 3` starts timing the tests.

9. In the work window, run the tests:

   ```bash
   pytest
   ```

   You should see `pytest-9.2.0` near the top and `5 passed` at the end.

10. In the stopwatch window, press Return. `Lap 4` starts timing the commit.

11. In the work window, commit the change with a message that names the issue:

    ```bash
    git commit -am "Update pytest to 9.2.0, closes #1"
    ```

    You should see `1 file changed, 1 insertion(+), 1 deletion(-)`.

12. In the stopwatch window, press S. Don't press Return first, or you'll add a fifth lap. You should see four laps, the total, and `Saved to ~/stopwatch-times.txt`.

13. In the work window, print the saved times:

    ```bash
    cat ~/stopwatch-times.txt
    ```

    You should see the same four lap times and total that the stopwatch shows.

14. Open a new file for your baseline:

    ```bash
    nano baseline.md
    ```

    Type these lines with your own times in place of the placeholders:

    ```text
    Baseline: update pytest to 9.2.0, issue #1

    Read the issue: <your Lap 1 time>
    Make the change: <your Lap 2 time>
    Run the tests: <your Lap 3 time>
    Commit: <your Lap 4 time>
    Total: <your total>
    ```

    Save and close the file the same way: Control-O, Return, Control-X.

15. Check that the baseline stayed out of the commit:

    ```bash
    git status
    ```

    You should see `baseline.md` under `Untracked files`. Keep that file, so you can compare a coding agent's run on the same task with yours.

## Clean up

Delete the GitHub repository, which deletes its issue too. The first command gives `gh` permission to delete repositories, and the second asks you to confirm:

```bash
gh auth refresh -h github.com -s delete_repo
gh repo delete <your GitHub username>/billing-api
```
