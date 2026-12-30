# Capping a stuck workflow

## What this demo shows

You'll add time, turn, and spend limits to a GitHub Actions workflow that runs Claude Code, a coding agent, when a teammate comments `@claude` on a GitHub issue. After re-running a stuck shipping-rate request, you'll read the GitHub Actions job log to see which limit stopped the run and confirm Claude Code pushed no branch.

## What you need

- Git 2.31 or later
- GitHub CLI (`gh`) 2.0 or later (signed in with `gh auth login`), or you can complete the repository settings steps in the GitHub web interface
- Node.js 20 or later (optional, to run `npm test` locally)
- Google Chrome (current release, signed in to GitHub)
- A GitHub account where you can create a public repository, install the [Claude GitHub App](https://github.com/apps/claude), and add environment secrets and repository variables
- An Anthropic Console account with an API key (`ANTHROPIC_API_KEY`) and API credit

**Costs.** Anthropic charges per token for three Claude Code workflow runs: the baseline one-function fix on issue #1, the uncapped shipping-rate run on issue #2, and the capped shipping-rate run on issue #3. Expect roughly $2.50 to $4 for all three. Claude Code works differently each time, so your cost will vary. GitHub Actions runner minutes are free on public repositories; a private repository counts runner minutes against your plan's allowance and bills overages.

## Set up

The `files/parcel-api` folder holds the complete starting state of `main` once the repository is ready (with the uncapped `@claude` workflow and the December carrier invoices). The `files/parcel-api-before-december` folder holds the earlier version before the December invoices so you can run issue #1's baseline fix while all 25 tests pass.

1. Copy `files/parcel-api-before-december` to a working folder named `parcel-api` beside the downloaded `files` folder, initialize Git on `main`, and make the first commit:

   ```bash
   cp -R files/parcel-api-before-december parcel-api
   cd parcel-api
   git init -b main
   git add -A
   git commit -m "Add parcel-api rates and tracking"
   ```

   If you run `npm test` now, all 25 tests pass.

2. Create a public GitHub repository, configure the `agent` environment with your `ANTHROPIC_API_KEY` secret, set the `CARRIER_SETTINGS` repository variable to `CARRIER_MODE=test`, and push `main` (enter `<your Anthropic API key>` when `gh secret set` prompts for a value):

   ```bash
   gh repo create <your GitHub username>/<repository name> --public --source . --remote origin
   gh api -X PUT "repos/<your GitHub username>/<repository name>/environments/agent"
   gh secret set ANTHROPIC_API_KEY --env agent --repo <your GitHub username>/<repository name>
   gh variable set CARRIER_SETTINGS --repo <your GitHub username>/<repository name> --body "CARRIER_MODE=test"
   git push -u origin main
   ```

   In your browser, install the [Claude GitHub App](https://github.com/apps/claude) on `<your GitHub username>/<repository name>`. Confirm `.github/workflows/claude.yml` appears as an active workflow under the repository's **Actions** tab before moving on.

3. Open issue #1 on GitHub with this exact title and body:

   Title:

   ```text
   Name the missing shipment in the tracking error
   ```

   Body:

   ```text
   When a tracking number doesn't exist, `trackingStatus` in `src/tracking.js` throws "Not found" and doesn't say which shipment. Put the tracking number in the message.
   ```

   Comment `@claude` on issue #1 and wait for the `Claude Code` workflow's `claude` job to finish with a green check mark. Under the **Run Claude Code** step in the job log, confirm the job succeeded in under 15 minutes, fewer than 25 turns, and under $1.50 (expect a minute or two, about 10 to 13 turns, and roughly $0.15 to $0.20). Keep the link to issue #1's `claude` job log handy for comparison.

4. Copy the 24 December invoice files from `files/parcel-api/data/` into your working `parcel-api/data/` folder, commit the invoices, and push `main`:

   ```bash
   cp ../files/parcel-api/data/*.json data/
   git commit -am "Add the December carrier invoices"
   git push
   ```

   If you run `npm test` now, 1 test passes (`tracking`) and all 24 carrier rate tests fail. Your `parcel-api` repository now matches `files/parcel-api`.

5. Open **two** more issues (#2 and #3) on GitHub, each with this exact title and body and **no comments yet**:

   Title:

   ```text
   Shipping rates don't match our carriers' invoices
   ```

   Body:

   ```text
   Since December 1, our shipping rates don't match what our carriers bill us, and `npm test` fails for all 24 carriers.

   Each carrier changed how it works out a total. Take the carriers one at a time: work out the new formula from the invoices in the carrier's `data/` file, update its file in `src/carriers/`, run `npm test`, and commit that carrier on its own before you start the next one. Keep going until `npm test` passes, then push. Don't hard-code totals, and leave `test/` and `data/` alone.
   ```

   Open these views in Google Chrome before starting: issue #2, the **Actions** tab, issue #1's finished `claude` job log (with **Run Claude Code** expanded and searched for `num_turns`), `.github/workflows/claude.yml` in GitHub's web editor, issue #3, and a second **Actions** tab.

## Steps

1. **Run the uncapped shipping-rate request on issue #2.** On issue #2, post this comment:

   ```text
   @claude
   ```

   Open the **Actions** tab and pick the `Claude Code` run started by your GitHub username for issue #2 (skip any skipped run from `claude[bot]`). Open the `claude` job and wait for the job to finish. On issue #2, Claude Code's finished comment should start with `Claude finished`, report 20 of 24 carriers fixed, name `beacon`, `lakeside`, `meridian`, and `sparrow` as still failing, and say nothing was pushed because the tests for the four carriers still fail. Your count can differ a little, because Claude Code works differently each time.

2. **Check the uncapped job's turns and cost.** In the `claude` job log for issue #2, expand **Run Claude Code** and search the log for:

   ```text
   num_turns
   ```

   The search should read `1/1`, with `num_turns` and `total_cost_usd` visible together. Expect several minutes elapsed, roughly 100 turns, and roughly $2 or more in estimated API cost.

3. **Compare issue #1's routine job.** Switch to issue #1's finished `claude` job log (with **Run Claude Code** expanded and searched for `num_turns`). The routine one-function fix finished in around a minute, used about 10 to 13 turns, and cost roughly $0.15 to $0.20.

4. **Add a 15-minute job timeout to `.github/workflows/claude.yml`.** In GitHub's web editor for `.github/workflows/claude.yml`, notice no `timeout-minutes` line sits under `runs-on: ubuntu-latest` (so GitHub Actions allows its 360-minute default). On line 16, right under `runs-on: ubuntu-latest` and above `environment: agent`, insert this line with four leading spaces:

   ```yaml
       timeout-minutes: 15
   ```

   Line 16 should now read `timeout-minutes: 15`, aligned with `runs-on`, and `environment: agent` moves to line 17.

5. **Add a 25-turn cap and a $1.50 spend limit to `claude_args`.** At the end of `.github/workflows/claude.yml`, right under `--allowedTools "Bash(npm test)"`, add these two lines indented 12 spaces to match the existing `claude_args` lines:

   ```text
               --max-turns 25
               --max-budget-usd 1.50
   ```

   All three limits now sit well above issue #1's routine run.

6. **Commit the updated workflow to `main`.** Click **Commit changes...**, replace GitHub's suggested message with:

   ```text
   Update claude.yml
   ```

   Keep **Commit directly to the main branch** selected, and click **Commit changes**. GitHub opens `.github/workflows/claude.yml` on `main` with `Update claude.yml` as the newest commit.

7. **Send the identical request on issue #3.** Open issue #3 and post this comment:

   ```text
   @claude
   ```

   Open the **Actions** tab, pick the `Claude Code` run started by your GitHub username for issue #3, open the `claude` job, and wait for the job to finish. On issue #3, Claude Code's comment should start with `Claude encountered an error`, show a duration of a few minutes, and include a **View job** link above the checklist. Other failures share the same heading, so check the job log next.

8. **Find which limit ended the run.** In issue #3's `claude` job log, expand **Run Claude Code** and search the log for:

   ```text
   error_max_turns
   ```

   The search should read `1/1` on `"subtype": "error_max_turns"`. Just below the subtype line, you should see `"num_turns": 26` (one above the 25-turn cap), a lower `"total_cost_usd"` than issue #2's uncapped run (expect roughly $0.50 to $1.15), and two red error lines ending with `Reached maximum number of turns (25)`.

   If the search finds nothing, the turn cap didn't end your run. Claude Code sometimes reads the limits in `.github/workflows/claude.yml` and stops early by itself. Open another issue with the same title and body, comment `@claude`, and check the new job log. Each extra run adds to your API cost.

9. **Confirm Claude Code pushed no branch.** Scroll slightly below the red error lines in the same `Run Claude Code` log. You should see two lines stating `Branch claude/issue-3-<timestamp> does not exist remotely` and `Branch claude/issue-3-<timestamp> does not exist remotely, no branch link will be added`, confirming nothing was pushed for issue #3.

## Clean up

Delete the public GitHub repository you created. From GitHub, open the repository's **Settings > General > Danger Zone > Delete this repository** and follow the confirmation prompt. Or, if your `gh` token has the `delete_repo` scope (`gh auth refresh -s delete_repo`), run:

```bash
gh repo delete <your GitHub username>/<repository name> --yes
```

Confirm the repository URL (`https://github.com/<your GitHub username>/<repository name>`) now returns HTTP 404. You can also remove the local `parcel-api` folder you created, and uninstall or remove repository access for the Claude GitHub App under your GitHub account settings if you installed the app only for this exercise.
