"""Static checks for the manual ATLAS live-test workflow."""

from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "atlas-live-test.yml"

CHECKOUT_SHA = "3d3c42e5aac5ba805825da76410c181273ba90b1"
SETUP_PYTHON_SHA = "6d4fd22b20465ccc0f7354476588e8df7c9ca0e0"
UPLOAD_ARTIFACT_SHA = "cf430e030ddbb5b0abf93d22962f4752f3646cd9"
ALLOWED_JOBS = {"tai_weekly_tradie_ai_brief"}


def _load():
    text = WORKFLOW.read_text(encoding="utf-8")
    return text, yaml.safe_load(text)


def _on(data: dict) -> dict:
    # YAML may parse the key `on` as boolean True.
    value = data.get("on", data.get(True))
    assert isinstance(value, dict)
    return value


def test_workflow_file_exists():
    assert WORKFLOW.is_file()


def test_triggers_are_workflow_dispatch_only():
    text, data = _load()
    on = _on(data)
    assert set(on) == {"workflow_dispatch"}
    for forbidden in ("push", "pull_request", "schedule", "workflow_run",
                      "repository_dispatch", "release", "issues"):
        assert forbidden not in on
        assert f"\n  {forbidden}:" not in text
    assert "cron:" not in text
    inputs = on["workflow_dispatch"]["inputs"]
    job = inputs["job"]
    assert job["type"] == "choice"
    assert set(job["options"]) == ALLOWED_JOBS
    assert job["default"] == "tai_weekly_tradie_ai_brief"


def test_permissions_timeout_and_concurrency():
    _text, data = _load()
    assert data["permissions"]["contents"] == "read"
    assert data["permissions"] == {"contents": "read", "actions": "read"}
    assert data["concurrency"] == {
        "group": "atlas-live",
        "cancel-in-progress": False,
    }
    jobs = data["jobs"]
    assert len(jobs) == 1
    job = next(iter(jobs.values()))
    assert job["timeout-minutes"] == 10
    assert job["runs-on"] == "ubuntu-latest"
    assert job.get("permissions") is None


def test_checkout_and_action_pins():
    _text, data = _load()
    job = next(iter(data["jobs"].values()))
    uses = [step.get("uses") for step in job["steps"] if "uses" in step]
    assert uses == [
        f"actions/checkout@{CHECKOUT_SHA}",
        f"actions/setup-python@{SETUP_PYTHON_SHA}",
        f"actions/upload-artifact@{UPLOAD_ARTIFACT_SHA}",
    ]
    checkout = next(step for step in job["steps"] if "checkout@" in step.get("uses", ""))
    assert checkout["with"]["persist-credentials"] is False
    upload = next(step for step in job["steps"] if "upload-artifact@" in step.get("uses", ""))
    assert upload["with"]["retention-days"] == 7
    assert upload.get("if") == "always()"


def test_guards_live_flag_and_no_secret_echo():
    text, data = _load()
    assert "set -x" not in text
    assert "set +x" in text
    assert "ATLAS_OPENROUTER_DEV_KEY" in text
    assert "ATLAS_ALLOW_LIVE" in text
    assert "refs/heads/atlas-mvp" in text
    assert "echo of env" not in text
    assert "printenv" not in text
    assert "env |" not in text
    assert "--require-hashes" in text
    job = next(iter(data["jobs"].values()))
    live_steps = [
        step for step in job["steps"]
        if isinstance(step.get("env"), dict)
        and "OPENROUTER_API_KEY" in step["env"]
    ]
    assert len(live_steps) == 1
    env = live_steps[0]["env"]
    assert env["ATLAS_ALLOW_LIVE"] == "1"
    assert "secrets.ATLAS_OPENROUTER_DEV_KEY" in str(env["OPENROUTER_API_KEY"])
    other_envs = [
        step.get("env", {}) for step in job["steps"]
        if step is not live_steps[0]
    ]
    for env in other_envs:
        assert "OPENROUTER_API_KEY" not in env
        assert "ATLAS_ALLOW_LIVE" not in env
        assert "ATLAS_OPENROUTER_DEV_KEY" not in str(env)



def test_24h_guard_runs_after_checkout_before_secrets():
    text, data = _load()
    steps = data["jobs"]["live-test"]["steps"]
    names = [st.get("name", "") for st in steps]
    checkout = names.index("Check out repository")
    guard_i = names.index("Guard one live run per 24 hours")
    setup = names.index("Set up Python")
    install = names.index("Install hashed dependencies")
    live = names.index("Guard secret and run ATLAS job")
    assert checkout < guard_i < setup < install < live
    guard = steps[guard_i]
    assert set(guard["env"]) == {"GITHUB_TOKEN", "ATLAS_WORKFLOW_FILE"}
    assert guard["env"]["ATLAS_WORKFLOW_FILE"] == "atlas-live-test.yml"
    assert "github.token" in str(guard["env"]["GITHUB_TOKEN"])
    assert "live_guard.py" in guard["run"]
    assert "gh api" not in text
    assert "GH_TOKEN" not in text
    # no step at or before the 24h guard sees the OpenRouter secret
    for st in steps[: guard_i + 1]:
        assert "ATLAS_OPENROUTER_DEV_KEY" not in str(st)
        assert "OPENROUTER_API_KEY" not in str(st)
        assert "ATLAS_ALLOW_LIVE" not in str(st)
    assert data["permissions"] == {"contents": "read", "actions": "read"}
    assert "write" not in str(data["permissions"])
    # no write permission anywhere in the workflow
    assert "actions: write" not in text
    assert "contents: write" not in text
