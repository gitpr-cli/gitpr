"""Unit tests for creating a retroactive Issue from an existing Pull Request."""

import asyncio
from unittest.mock import MagicMock, patch

from click.testing import CliRunner

from src.infrastructure.scm.azure_devops_provider import AzureDevOpsProvider
from src.infrastructure.scm.base import (
    IssueResult,
    PullRequestResult,
    RepoRef,
    TransferTargetRepo,
)
from src.infrastructure.scm.bitbucket_provider import BitbucketProvider
from src.infrastructure.scm.github_provider import GitHubProvider
from src.infrastructure.scm.gitlab_provider import GitLabProvider
from src.issue_engine import build_pr_issue_context, generate_issue_content
from src.ui.issue_app import IssueApp
from src.ui.pr_picker_app import (
    PrPickerApp,
    filter_pull_requests,
    format_pr_option_label,
    pr_display_state,
)


def _sample_repo(provider="github"):
    return RepoRef(raw="acme/app", workspace="acme", name="app", provider=provider)


def _sample_pr(**overrides):
    defaults = dict(
        id=42,
        url="https://github.com/acme/app/pull/42",
        number=42,
        state="closed",
        source_branch="feat/login",
        target_branch="main",
        provider="github",
        created_at="2026-12-01T10:00:00Z",
        merged_at="2026-12-02T12:00:00Z",
        closed_at="2026-12-02T12:00:00Z",
        title="Add OAuth login",
        description="Implements OAuth2 callback and session storage.",
    )
    defaults.update(overrides)
    return PullRequestResult(**defaults)


def test_pr_result_defaults_and_provider_mapping():
    pr = PullRequestResult(
        id=1,
        url="u",
        number=1,
        state="open",
        source_branch="a",
        target_branch="b",
        provider="github",
    )
    assert pr.title == ""
    assert pr.description == ""

    gh = GitHubProvider("tok")
    fake_resp = MagicMock()
    fake_resp.status_code = 200
    fake_resp.json.return_value = {
        "number": 7,
        "html_url": "https://github.com/acme/app/pull/7",
        "state": "closed",
        "title": "GH PR Title",
        "body": "GH PR Body",
        "head": {"ref": "feat/x"},
        "base": {"ref": "main"},
        "created_at": "2026-12-01T00:00:00Z",
        "merged_at": "2026-12-02T00:00:00Z",
        "closed_at": "2026-12-02T00:00:00Z",
    }
    with patch.object(gh, "_request", return_value=fake_resp):
        gh_pr = gh.get_pull_request(_sample_repo(), 7)
    assert gh_pr.title == "GH PR Title"
    assert gh_pr.description == "GH PR Body"
    assert gh_pr.merged_at == "2026-12-02T00:00:00Z"

    gl = GitLabProvider("tok")
    gl_pr = gl._to_result(
        {
            "iid": 9,
            "web_url": "https://gitlab.com/acme/app/-/merge_requests/9",
            "state": "merged",
            "source_branch": "s",
            "target_branch": "t",
            "title": "GL MR",
            "description": "GL desc",
        }
    )
    assert gl_pr.title == "GL MR"
    assert gl_pr.description == "GL desc"

    bb = BitbucketProvider("tok", username="user")
    bb_pr = bb._to_result(
        {
            "id": 11,
            "state": "MERGED",
            "title": "BB PR",
            "description": "BB desc",
            "source": {"branch": {"name": "s"}},
            "destination": {"branch": {"name": "t"}},
            "links": {"html": {"href": "https://bitbucket.org/acme/app/pull-requests/11"}},
        }
    )
    assert bb_pr.title == "BB PR"
    assert bb_pr.description == "BB desc"

    az = AzureDevOpsProvider("tok", organization="org", project="proj")
    az_pr = az._to_result(
        {
            "pullRequestId": 13,
            "status": "completed",
            "title": "AZ PR",
            "description": "AZ desc",
            "sourceRefName": "refs/heads/s",
            "targetRefName": "refs/heads/t",
        }
    )
    assert az_pr.title == "AZ PR"
    assert az_pr.description == "AZ desc"


def test_build_pr_issue_context_includes_metadata_description_and_diff():
    pr = _sample_pr()
    ctx = build_pr_issue_context(pr, "diff --git a/x.py b/x.py\n+hello")
    assert "PR #42: Add OAuth login" in ctx
    assert "State: merged" in ctx
    assert "Branches: feat/login -> main" in ctx
    assert "Date: 2026-12-02" in ctx
    assert "PR Description:" in ctx
    assert "Implements OAuth2 callback" in ctx
    assert "PR Diff:" in ctx
    assert "+hello" in ctx


def test_generate_issue_content_pr_context_uses_pr_prompt():
    with (
        patch("src.issue_engine.get_ai_provider", return_value="gemini"),
        patch("src.issue_engine.get_api_key", return_value="fake-key"),
        patch("src.issue_engine.get_api_model", return_value="gemini-pro-latest"),
        patch("src.issue_engine.get_skill_context", return_value="SYS"),
        patch("src.issue_engine.get_cached_response", return_value=None),
        patch("src.issue_engine.save_cached_response"),
        patch("src.metrics.log_command_metric"),
        patch(
            "src.issue_engine.call_ai_model",
            return_value={"titulo": "Retro issue", "corpo": "Body"},
        ) as mock_call,
    ):
        result = generate_issue_content("PR #42: Add OAuth login\ndiff...", context_type="pr")

    assert result == {"titulo": "Retro issue", "corpo": "Body"}
    called_prompt = mock_call.call_args.args[3]
    assert "PULL REQUEST CONTEXT" in called_prompt


def test_pr_picker_helpers_and_filters():
    prs = [
        _sample_pr(number=1, state="open", merged_at="", title="Fix typo", source_branch="fix/typo"),
        _sample_pr(number=2, state="closed", merged_at="2026-12-05T00:00:00Z", title="Add login"),
        _sample_pr(number=3, state="closed", merged_at="", title="Old spike", source_branch="spike/old"),
    ]
    assert pr_display_state(prs[0]) == "open"
    assert pr_display_state(prs[1]) == "merged"
    assert pr_display_state(prs[2]) == "closed"
    assert "#2 [merged] Add login" in format_pr_option_label(prs[1])

    assert [p.number for p in filter_pull_requests(prs, state_filter="merged")] == [2]
    assert [p.number for p in filter_pull_requests(prs, query="typo")] == [1]
    assert [p.number for p in filter_pull_requests(prs, query="#3")] == [3]


def test_pr_picker_app_limit_and_cancel():
    prs = [_sample_pr(number=i, merged_at=f"2026-12-{i:02d}T00:00:00Z") for i in range(1, 32)]
    app = PrPickerApp(prs, repo_info="acme/app", limit=30)
    assert len(app.all_prs) == 30
    assert app.all_prs[0].number == 31

    async def _run():
        async with app.run_test() as pilot:
            await pilot.press("escape")
        return app.selected_pr

    assert asyncio.run(_run()) is None


def test_issue_app_skip_registry_but_keeps_transfer_flow():
    provider = MagicMock()
    provider.name = "github"
    provider.create_issue.return_value = IssueResult(
        id=101,
        url="https://github.com/acme/app/issues/101",
        number=101,
        provider="github",
    )
    target = TransferTargetRepo(
        id="repo-2",
        full_name="acme/other",
        owner="acme",
        name="other",
        provider="github",
        same_owner=True,
    )
    provider.list_transferable_repos.return_value = [target]
    provider.transfer_issue.return_value = IssueResult(
        id=202,
        url="https://github.com/acme/other/issues/202",
        number=202,
        provider="github",
    )

    app = IssueApp(
        issue_data={"titulo": "Doc PR #42", "corpo": "Body"},
        repo_info="acme/app",
        github_token="tok",
        provider=provider,
        repo_ref=_sample_repo(),
        record_in_registry=False,
        learn_more_doc="issue-by-pr.md",
    )

    with (
        patch("src.ui.issue_app.resolve_issue_transfer_enabled", return_value=True),
        patch("src.ui.issue_app.register_created_issue") as mock_register,
        patch("src.metrics.log_command_metric"),
    ):
        async def _run():
            async with app.run_test() as pilot:
                app.action_create_issue()
                await pilot.pause()
                app._on_transfer_choice(target)
                await pilot.pause()

        asyncio.run(_run())

    provider.list_transferable_repos.assert_called_once()
    provider.transfer_issue.assert_called_once()
    mock_register.assert_not_called()
    assert "acme/other" in app.final_message
    assert "https://gitpr.natanfiuza.dev.br/docs/issue-by-pr" in app.final_message


def test_cli_pr_validations():
    from src.main import cli as cli_main

    runner = CliRunner()

    with patch("src.main.log_usage"):
        res = runner.invoke(cli_main, ["--pr", "42"])
        assert "--issue" in res.output

        res_neg = runner.invoke(cli_main, ["-is", "--pr=-5"])
        assert res_neg.exit_code != 0

        res_hist = runner.invoke(cli_main, ["-is", "--pr", "42", "--history"])
        assert "cannot be combined" in res_hist.output

        res_blame = runner.invoke(cli_main, ["-is", "--pr", "42", "--blame", "a.py:1-2"])
        assert "cannot be combined" in res_blame.output
