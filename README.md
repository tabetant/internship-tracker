# internship-tracker

> **Status:** In active development. This is the production rewrite of [`internship-tracker-claudecode`](https://github.com/tabetant/internship-tracker-claudecode), the v1 Claude Code multi-agent implementation.

A multi-source internship discovery system that scrapes 18+ portals daily, scores every posting against my profile, and surfaces priority matches. The v1 lives [here](https://github.com/tabetant/internship-tracker-claudecode) and demonstrates the agentic-workflow design end-to-end (frozen May 7, 2026).

This repo is the production rebuild: Python orchestration via the Anthropic SDK, containerized with Docker, deployed on AWS Fargate with EventBridge scheduling, infrastructure managed via Terraform.

## Why a rewrite

The v1 works. It's run daily for weeks and has produced 239 scored applications. But it has three architectural limitations that make it unsuitable as a production system:

1. **Couples to Claude Code as a runtime.** Calling the `claude` CLI from cron is fine for a personal tool, but it pins the system to an interactive-use binary, which makes containerization and observability awkward.
2. **Runs on my laptop.** `launchd` only fires when my MacBook is awake. The system should run regardless of my hardware state.
3. **No infrastructure-as-code.** Supabase configured by clicking, env vars set by hand, no migration path to a real cloud environment.

The v2 addresses all three. The agent design — single-writer pattern, hard filters before scoring, priority-source flag, on-demand outreach — carries forward unchanged.

## Roadmap (Phase 1)

| Milestone | Scope | Status |
|---|---|---|
| **M1** | Pythonize orchestration. Replace coordinator/intelligence/db-writer Claude Code agents with Python modules using the Anthropic SDK directly. | In progress |
| **M2** | Dockerize. Multi-stage build on `mcr.microsoft.com/playwright/python` so the scraper's headless Chromium ships with the image. | Pending |
| **M3** | AWS foundation. ECR for the image, Secrets Manager for env config, manual Fargate task to validate the container runs in the cloud. Includes a $10/month billing alarm and IAM user with MFA. | Pending |
| **M4** | EventBridge daily 8am ET schedule, CloudWatch logs, SNS notifications on failure. | Pending |
| **M5** | Terraform IaC. Everything in M3 and M4 expressed as code. | Pending |

Target window: **end of June 2026**.

## Repo layout (current)

```
config/                  # Python settings module (settings.py)
db/                      # Supabase client, schema migrations, helpers
notify/                  # Resend digest notifier (currently unwired — see note below)
scraper/                 # Python scraping modules (Playwright + httpx for JSON APIs)
tracker/                 # CLI for managing applications (list, update, followup, stats)
frontend/                # Next.js review dashboard, localhost only
requirements.txt
.env.example
.gitignore
```

The new orchestration code (`agents/coordinator.py`, `agents/intelligence.py`, `agents/db_writer.py`) lands in M1.

## Local setup

Requires Python 3.11+ and Node 22+. The frontend uses Next.js 14.

```bash
# clone
git clone https://github.com/tabetant/internship-tracker.git
cd internship-tracker

# python deps
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium

# env config
cp .env.example .env
# fill in ANTHROPIC_API_KEY, SUPABASE_URL, SUPABASE_SERVICE_KEY at minimum

# frontend deps (optional, for the review dashboard)
cd frontend && npm install && cd ..
```

## Running things

Scrape one source (dry run, prints NDJSON to stdout, no DB writes):

```bash
python3 -m scraper.runner --source github_md --dry-run
```

Manage applications via the CLI:

```bash
python3 -m tracker.cli list --eligible
python3 -m tracker.cli stats
python3 -m tracker.cli update <app_id> applied
```

Run the review dashboard:

```bash
cd frontend && npm run dev
# → http://localhost:3000/dashboard
```

## Notes on current state

- **Resend digest is unwired.** The code in `notify/resend.py` is graceful: with no `RESEND_API_KEY` set, it logs a warning and no-ops. This will be wired up properly when env config moves to AWS Secrets Manager in M3.
- **`tracker/` and `frontend/` carry over from v1 unchanged.** They talk to Supabase directly, so they're independent of the orchestration rewrite.
- **No daily cron in this repo yet.** The v1 launchd cron continues running until M3 + M4 land. The cutover is a single PR at the end of M4: disable launchd in v1, enable EventBridge in v2.

## Reference: v1 architecture

The v1 README has the full multi-agent architecture diagram, agent responsibilities, and design rationale: <https://github.com/tabetant/internship-tracker-claudecode>

---

Built by [Antoine Tabet](https://github.com/tabetant).
