# ATLAS live-test setup

Instructions for the first controlled GitHub Actions live test of the
weekly That AI Bloke brief. This document does not authorise a live run,
storing a key, a merge to `main`, a deploy, or a schedule.

Spending caps stay at US$0.30 per run, US$1 per day and US$20 per month
(`runner/config/limits.yaml`). Provider-side limits below are extra
guards, not a replacement for those caps.

The workflow file is `.github/workflows/atlas-live-test.yml` on
`atlas-mvp` only.

## 1. Create a dedicated OpenRouter development key

Do not reuse a production key. Do not paste the key into chat, email, or
a Git commit.

Official references:

- Authentication and key limits: [OpenRouter authentication](https://openrouter.ai/docs/api/reference/authentication)
- Per-key credit caps and reset behaviour: [Capping shared agent keys](https://openrouter.ai/docs/guides/best-practices/capping-shared-agent-keys)
- Checking remaining credit: [API credit and rate limits](https://openrouter.ai/docs/api_reference/limits) (`GET https://openrouter.ai/api/v1/key`)

Steps (OpenRouter dashboard, including a mobile browser):

1. Sign in at [openrouter.ai](https://openrouter.ai) and open the API
   keys page (dashboard **Keys**, typically
   [openrouter.ai/settings/keys](https://openrouter.ai/settings/keys)).
2. Create a new key. Name it `atlas-dev`.
3. Set a **credit limit** of **US$2**. Official docs: give the key a
   name and choose a credit limit. Once a key has used its credit
   limit, requests are rejected until you raise the limit on the key’s
   page, or, for a daily, weekly or monthly limit, until the limit
   resets.
4. Leave the reset interval unset so the US$2 cap is a **lifetime** cap
   for this one-off test. Official docs: `limit_reset` may be `daily`,
   `weekly` or `monthly` for a rolling allowance that resets at midnight
   UTC; leave it unset for a lifetime cap. A lifetime cap is the safer
   choice here so the key cannot spend another US$2 after a reset.
5. Do not leave the key unlimited. Official docs: a key with no limit
   lets a leaked key or a runaway agent spend your entire balance,
   including any auto top-ups.
6. Copy the key once from the dashboard and store it only in the GitHub
   secret in the next section. OpenRouter may not show the full value
   again.
7. To revoke the key later, open the same key settings / API keys page
   and delete it. Official docs: if a key is exposed, visit your key
   settings page, delete the compromised key, and create a new one.

The ATLAS runner still enforces its own US$0.30 / US$1 / US$20 caps.
The OpenRouter key limit is a provider-side hard stop.

## 2. Store the key as a GitHub Actions secret (do this yourself)

This step is **not yet approved** in Mission 005. When you are ready,
add the secret yourself. Do not paste it into chat.

Official path, including when the Settings tab is hidden behind a menu
(typical on a phone browser): [Using secrets in GitHub Actions](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets)

1. On GitHub, open the `Peejetta/atlas-portable` repository.
2. Under the repository name, tap **Settings**. If you cannot see the
   Settings tab, open the **…** dropdown, then tap **Settings**. If the
   mobile site still hides Settings, request the desktop site in Safari
   or Chrome and try again.
3. In the **Security** section of the sidebar, select **Secrets and
   variables**, then tap **Actions**.
4. Tap the **Secrets** tab, then **New repository secret**.
5. Name: `ATLAS_OPENROUTER_DEV_KEY` (must match the workflow exactly).
6. Secret: paste the `atlas-dev` key value.
7. Tap **Add secret**.

The workflow reads this secret only in the live-run step, as
`OPENROUTER_API_KEY`. It is not printed. An empty or missing secret
fails the guard step.

## 3. Set a GitHub Actions spending budget

Official references (current as of 21 November 2026):

- [Setting up budgets](https://docs.github.com/en/billing/how-tos/set-up-budgets)
- [Product usage included with each plan](https://docs.github.com/en/billing/reference/product-usage-included)
- [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)

What the docs say:

- GitHub Free includes **US$12/month** of Actions compute; GitHub Pro
  includes **US$18/month**. Standard Linux 2-core runners cost
  **US$0.006 per minute**, so the Free allowance is about 2,000 minutes.
- After the included amount is consumed, additional usage is billed to
  your account **if a valid payment method is on file**.
- Official wording: “If your account does not have a valid payment
  method on file, usage is blocked once you consume the included
  compute usage.”
- A budget only **hard-stops** further spending if you select
  **Stop usage when budget limit is reached**. Official wording: if you
  do not select that option, “you will be notified by email if you
  exceed your budget, but usage will not be stopped.”
- Official example: budgets apply to **additional billable** Actions
  usage after included compute is consumed. A **US$0** product-level
  Actions budget with “Stop usage when budget limit is reached” is
  therefore the right setting to block overage. Included Free/Pro
  compute should still be usable until that included amount is
  exhausted. Also turn on included-usage email alerts at 90% and 100%.

The documented REST budgets API is organisation-only
(`GET`/`POST /organizations/{org}/settings/billing/budgets`) and
requires an organisation admin or billing manager. This repository is
on a personal account, so the budget must be created in the GitHub
Settings UI. The development token was not used to create a budget.

Exact personal-account steps from the official how-to:

1. Open your billing overview: [github.com/settings/billing](https://github.com/settings/billing).
2. Click **Budgets and alerts**.
3. Click **New budget**.
4. Under **Budget Type**, select **Product-level budget**, then choose
   **Actions** from the product dropdown.
5. Under **Budget scope**, choose either the whole account or the
   `atlas-portable` repository.
6. Under **Budget**, set the amount to **US$0**.
7. Select **Stop usage when budget limit is reached**. This is the
   option that actually stops usage.
8. Under **Alerts**, select **Receive budget threshold alerts** if you
   want email and a banner at 75%, 90% and 100% of the budget.
9. Click **Create budget**.
10. On the same **Budgets and alerts** page, under **Included usage
    alerts**, select **Receive alerts when my included usage reaches
    90% and 100%**.

A 10-minute `ubuntu-latest` job at US$0.006/minute is about US$0.06 of
included compute, well inside the monthly allowance.

## 4. Default-branch limitation (Run workflow button)

Official docs:

- [Manually running a workflow](https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-workflow-runs/manually-running-a-workflow):
  “To trigger the `workflow_dispatch` event, your workflow must be in
  the default branch.” The UI steps also say the **Run workflow**
  button is shown for workflows that use `workflow_dispatch`.
- [Events that trigger workflows (`workflow_dispatch`)](https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/events-that-trigger-workflows#workflow_dispatch):
  “On the GitHub UI, the "Run workflow" button will be present if the
  workflow file exists on the default branch. Once a workflow has run
  at least once, you can dispatch it against any branch or tag via the
  GitHub API or GitHub CLI.”

This repository’s default branch is `main`. The workflow currently
exists only on `atlas-mvp`. Until the file also exists on `main`:

- The Actions tab will not show a **Run workflow** button for it
  (this is what you would use from an iPhone).
- `gh workflow run atlas-live-test.yml --ref atlas-mvp` and the REST
  dispatch API are also expected to fail, because the official
  requirement is that the file exists on the default branch *before*
  the first trigger.

Safe option, **not done and not approved here**:

- Later, approve a tiny commit to `main` that adds **only**
  `.github/workflows/atlas-live-test.yml` (same guards: refuse any ref
  other than `atlas-mvp`, refuse an empty secret). Do **not** merge the
  whole `atlas-mvp` branch. Do **not** change the default branch.
- After that commit, from an iPhone: open the repo → **Actions** →
  **atlas-live-test** → **Run workflow** → set the **Branch** dropdown
  to `atlas-mvp` → leave the job choice at `tai_weekly_tradie_ai_brief`
  → **Run workflow**.
- After it has run once, API/`gh workflow run --ref atlas-mvp` can
  also target the development branch.

Changing the default branch to `atlas-mvp` is not acceptable without
a separate approval. The first live run itself is still not approved.

## 5. What the workflow does

- Trigger: `workflow_dispatch` only, with a fixed job-name allowlist
  (no free-text reaching the shell).
- Permissions: `contents: read` and `actions: read` only. No write
  permission of any kind.
- 24-hour guard: after checkout (so the reviewed script
  `.github/scripts/live_guard.py` is present) and before setup-python,
  pip, or the OpenRouter secret. It uses the ephemeral `github.token`
  only in that step, lists every run of this workflow (paginated,
  every status including queued, failed and cancelled) and fails
  closed on API errors. It never rejects the current run. A later
  queued dispatch cannot block the earlier run; when that later run
  starts, it is refused. Re-runs (`run_attempt != 1`) are refused.
  Concurrency group `atlas-live` with `cancel-in-progress: false` is
  kept: overlapping runs still wait, and the guard then stops a
  second live test inside 24 hours.
- Spending caps on GitHub-hosted runners: each job starts with a
  **fresh SQLite ledger**, so the ATLAS **daily (US$1) and monthly
  (US$20) caps currently reset between Actions runs**. Only the
  **US$0.30 per-run cap** is enforced for that run. The US$2
  **lifetime** credit limit on the dedicated OpenRouter `atlas-dev`
  key is the independent provider-side safeguard across runs. See
  `docs/PERSISTENT-LEDGER-PROPOSAL.md` before any recurring or
  scheduled operation.
- Job timeout 10 minutes, plus shorter step timeouts.
- Actions pinned by full commit SHA; `persist-credentials: false`.
- Dependencies installed with `pip --require-hashes`.
- Offline pytest runs first (`--disable-socket`). The live job runs
  only if those tests pass.
- Live step sets `ATLAS_ALLOW_LIVE=1` and passes
  `secrets.ATLAS_OPENROUTER_DEV_KEY` only as `OPENROUTER_API_KEY`.
  Caps still come from `limits.yaml`. Scripts use `set +x` and do not
  echo the environment.
- Guards fail if `GITHUB_REF` is not `refs/heads/atlas-mvp` or if the
  secret is empty.
- Artifact and job summary contain only the brief markdown and the
  `atlas spend` ledger summary. Prompts, raw feed bodies and the
  SQLite database are not uploaded.

No live run has been triggered from this setup work.
