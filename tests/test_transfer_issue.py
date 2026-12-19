"""Unit tests for cross-repository issue transfer (GitHub, GitLab, auto-close, UI)."""

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from src.config import issue_transfer_enabled
from src.config_schema import FIELDS, STORE_PROJECT
from src.project_config import (
    ISSUE_TRANSFER_FIELD,
    load_project_field_values,
    read_project_config,
    resolve_issue_transfer_enabled,
    write_project_field_values,
)
from src.infrastructure.scm.azure_devops_provider import AzureDevOpsProvider
from src.infrastructure.scm.base import (
    IssueInfo,
    IssueResult,
    RepoRef,
    ScmNotSupportedError,
    ScmProviderError,
    TransferTargetRepo,
)
from src.infrastructure.scm.bitbucket_provider import BitbucketProvider
from src.infrastructure.scm.github_provider import GitHubProvider
from src.infrastructure.scm.gitlab_provider import GitLabProvider
from src.issue_autoclose.insert_close_line import has_closing_reference, insert_close_line
from src.issue_autoclose.issue_registry import IssueRegistry, RegisteredIssue
from src.issue_autoclose.register_created_issue import register_created_issue
from src.issue_autoclose.resolve_close_issue import (
    CloseIssueDecision,
    CloseIssueFlags,
    resolve_close_issue,
)
from src.ui.transfer_issue_screen import NO_TRANSFER_VALUE, build_transfer_options


def _mock_response(status_code, payload):
    resp = MagicMock()
    resp.status_code = status_code
    resp.json.return_value = payload
    resp.text = str(payload)
    return resp


class TestGitHubTransfer:
    def setup_method(self):
        self.provider = GitHubProvider(token="ghp_test")
        self.source = RepoRef(
            raw="https://github.com/acme/api.git",
            workspace="acme",
            name="api",
            provider="github",
        )

    def test_closing_line_for_url(self):
        url = "https://github.com/acme/web/issues/42"
        assert self.provider.closing_line_for_url(url) == f"close {url}"

    def test_graphql_url_for_saas_and_enterprise(self):
        assert self.provider._graphql_url() == "https://api.github.com/graphql"
        ghes = GitHubProvider(token="t", base_url="https://github.corp.com/api/v3")
        assert ghes._graphql_url() == "https://github.corp.com/api/graphql"

    def test_list_transferable_repos_filters_to_same_owner_writable(self):
        payload = [
            {
                "node_id": "R_1",
                "full_name": "acme/api",
                "owner": {"login": "acme"},
                "name": "api",
                "archived": False,
                "private": True,
                "permissions": {"push": True},
            },
            {
                "node_id": "R_2",
                "full_name": "acme/web",
                "owner": {"login": "acme"},
                "name": "web",
                "archived": False,
                "private": False,
                "permissions": {"push": True},
            },
            {
                "node_id": "R_3",
                "full_name": "acme/old",
                "owner": {"login": "acme"},
                "name": "old",
                "archived": True,
                "private": False,
                "permissions": {"admin": True},
            },
            {
                "node_id": "R_4",
                "full_name": "other-org/repo",
                "owner": {"login": "other-org"},
                "name": "repo",
                "archived": False,
                "private": False,
                "permissions": {"push": True},
            },
            {
                "node_id": "R_5",
                "full_name": "acme/readonly",
                "owner": {"login": "acme"},
                "name": "readonly",
                "archived": False,
                "private": False,
                "permissions": {"push": False, "admin": False, "triage": False},
            },
        ]
        with patch("src.infrastructure.scm.github_provider.requests.get") as mock_get:
            mock_get.return_value = _mock_response(200, payload)
            repos = self.provider.list_transferable_repos(self.source)

        assert [r.full_name for r in repos] == ["acme/web"]
        assert repos[0].id == "R_2"
        assert repos[0].same_owner is True

    def test_transfer_issue_executes_graphql_lookup_and_mutation(self):
        target = TransferTargetRepo(
            id="R_target",
            full_name="acme/web",
            owner="acme",
            name="web",
            provider="github",
            same_owner=True,
        )
        responses = [
            _mock_response(200, {"data": {"repository": {"issue": {"id": "I_123"}}}}),
            _mock_response(
                200,
                {
                    "data": {
                        "transferIssue": {
                            "issue": {
                                "id": "I_123",
                                "number": 77,
                                "url": "https://github.com/acme/web/issues/77",
                            }
                        }
                    }
                },
            ),
        ]
        with patch("src.infrastructure.scm.github_provider.requests.post") as mock_post:
            mock_post.side_effect = responses
            moved = self.provider.transfer_issue(self.source, 12, target)

        assert moved.number == 77
        assert moved.url == "https://github.com/acme/web/issues/77"
        assert moved.provider == "github"
        assert mock_post.call_count == 2
        mutation_vars = mock_post.call_args_list[1].kwargs["json"]["variables"]["input"]
        assert mutation_vars == {
            "issueId": "I_123",
            "repositoryId": "R_target",
            "createLabelsIfMissing": True,
        }

    def test_transfer_issue_raises_on_graphql_error(self):
        target = TransferTargetRepo(
            id="R_target",
            full_name="acme/web",
            owner="acme",
            name="web",
            provider="github",
            same_owner=True,
        )
        with patch("src.infrastructure.scm.github_provider.requests.post") as mock_post:
            mock_post.return_value = _mock_response(
                200, {"errors": [{"message": "Cannot transfer private to public"}]}
            )
            with pytest.raises(ScmProviderError, match="Cannot transfer private to public"):
                self.provider.transfer_issue(self.source, 12, target)


class TestGitLabTransfer:
    def setup_method(self):
        self.provider = GitLabProvider(token="glpat_test")
        self.source = RepoRef(
            raw="https://gitlab.com/acme/api.git",
            workspace="acme",
            name="api",
            provider="gitlab",
        )

    def test_closing_line_for_url(self):
        url = "https://gitlab.com/acme/web/-/issues/9"
        assert self.provider.closing_line_for_url(url) == f"Closes {url}"

    def test_list_transferable_repos_prioritizes_same_namespace(self):
        payload = [
            {
                "id": 10,
                "path_with_namespace": "other/zeta",
                "namespace": {"full_path": "other"},
                "path": "zeta",
                "archived": False,
                "visibility": "public",
            },
            {
                "id": 20,
                "path_with_namespace": "acme/api",
                "namespace": {"full_path": "acme"},
                "path": "api",
                "archived": False,
                "visibility": "private",
            },
            {
                "id": 30,
                "path_with_namespace": "acme/web",
                "namespace": {"full_path": "acme"},
                "path": "web",
                "archived": False,
                "visibility": "private",
            },
            {
                "id": 40,
                "path_with_namespace": "acme/archived",
                "namespace": {"full_path": "acme"},
                "path": "archived",
                "archived": True,
                "visibility": "private",
            },
        ]
        with patch("src.infrastructure.scm.gitlab_provider.requests.get") as mock_get:
            mock_get.return_value = _mock_response(200, payload)
            repos = self.provider.list_transferable_repos(self.source)

        assert [r.full_name for r in repos] == ["acme/web", "other/zeta"]
        assert repos[0].same_owner is True
        assert repos[1].same_owner is False

    def test_transfer_issue_posts_move_endpoint(self):
        target = TransferTargetRepo(
            id="30",
            full_name="acme/web",
            owner="acme",
            name="web",
            provider="gitlab",
            same_owner=True,
        )
        with patch("src.infrastructure.scm.gitlab_provider.requests.post") as mock_post:
            mock_post.return_value = _mock_response(
                201,
                {"iid": 9, "web_url": "https://gitlab.com/acme/web/-/issues/9"},
            )
            moved = self.provider.transfer_issue(self.source, 3, target)

        assert moved.number == 9
        assert moved.url == "https://gitlab.com/acme/web/-/issues/9"
        called_url = mock_post.call_args.args[0]
        assert called_url.endswith("/projects/acme%2Fapi/issues/3/move")
        assert mock_post.call_args.kwargs["json"] == {"to_project_id": 30}


class TestUnsupportedProviders:
    @pytest.mark.parametrize(
        "provider",
        [
            BitbucketProvider(token="bb_test", username="bb_user"),
            AzureDevOpsProvider(token="az_test", organization="org", project="proj"),
        ],
    )
    def test_raise_not_supported(self, provider):
        ref = RepoRef(raw="x", workspace="w", name="n", provider=provider.name)
        target = TransferTargetRepo(
            id="1", full_name="w/other", owner="w", name="other", provider=provider.name
        )
        with pytest.raises(ScmNotSupportedError):
            provider.list_transferable_repos(ref)
        with pytest.raises(ScmNotSupportedError):
            provider.transfer_issue(ref, 1, target)
        with pytest.raises(ScmNotSupportedError):
            provider.closing_line_for_url("https://example.com/issues/1")


class TestConfigAndOptions:
    def test_config_field_registered_with_false_default(self):
        matches = [f for f in FIELDS if f.key == "GITPR_ISSUE_TRANSFER"]
        assert len(matches) == 1
        assert matches[0].category == "issue"
        assert matches[0].default == "false"
        assert matches[0].store == STORE_PROJECT

    def test_project_config_round_trip_and_precedence(self, tmp_path, monkeypatch):
        cfg = tmp_path / ".gitpr" / "conf" / "gitpr.config.yml"
        monkeypatch.setattr("src.config.load_dotenv", lambda *_a, **_kw: None)
        monkeypatch.delenv("GITPR_ISSUE_TRANSFER", raising=False)

        assert resolve_issue_transfer_enabled(config_path=cfg) is False

        monkeypatch.setenv("GITPR_ISSUE_TRANSFER", "true")
        assert resolve_issue_transfer_enabled(config_path=cfg) is True

        # Project false overrides global true.
        write_project_field_values({ISSUE_TRANSFER_FIELD: "false"}, path=cfg)
        assert read_project_config(path=cfg).issue_transfer is False
        assert load_project_field_values(path=cfg)[ISSUE_TRANSFER_FIELD] == "false"
        assert resolve_issue_transfer_enabled(config_path=cfg) is False

        # Project true overrides global false.
        monkeypatch.setenv("GITPR_ISSUE_TRANSFER", "false")
        write_project_field_values({ISSUE_TRANSFER_FIELD: "true"}, path=cfg)
        assert read_project_config(path=cfg).issue_transfer is True
        assert load_project_field_values(path=cfg)[ISSUE_TRANSFER_FIELD] == "true"
        assert resolve_issue_transfer_enabled(config_path=cfg) is True

        # Removal falls back to global.
        write_project_field_values({}, removals=(ISSUE_TRANSFER_FIELD,), path=cfg)
        assert read_project_config(path=cfg).issue_transfer is None
        assert ISSUE_TRANSFER_FIELD not in load_project_field_values(path=cfg)
        assert resolve_issue_transfer_enabled(config_path=cfg) is False

    def test_issue_transfer_enabled_env_parsing(self, monkeypatch):
        monkeypatch.setattr("src.config.load_dotenv", lambda *_a, **_kw: None)
        monkeypatch.delenv("GITPR_ISSUE_TRANSFER", raising=False)
        assert issue_transfer_enabled() is False
        monkeypatch.setenv("GITPR_ISSUE_TRANSFER", "true")
        assert issue_transfer_enabled() is True
        monkeypatch.setenv("GITPR_ISSUE_TRANSFER", "false")
        assert issue_transfer_enabled() is False

    def test_build_transfer_options_order_and_default(self):
        repos = [
            TransferTargetRepo("2", "other/repo", "other", "repo", "gitlab", same_owner=False),
            TransferTargetRepo("1", "acme/web", "acme", "web", "gitlab", same_owner=True),
        ]
        options = build_transfer_options(repos)
        assert options[0][1] == NO_TRANSFER_VALUE
        assert options[1][1] == "1"
        assert options[1][0].startswith("★ acme/web")
        assert options[2] == ("other/repo", "2")


class TestAutoCloseTransferredIssue:
    def test_registry_round_trips_origin_repo(self, tmp_path):
        registry = IssueRegistry(tmp_path / ".gitpr" / "conf" / "issue.yml")
        target_ref = RepoRef(raw="acme/web", workspace="acme", name="web", provider="github")
        result = IssueResult(
            id=77,
            url="https://github.com/acme/web/issues/77",
            number=77,
            provider="github",
        )
        outcome = register_created_issue(
            SimpleNamespace(name="github"),
            target_ref,
            result,
            "Fix bug",
            "feat/x",
            registry=registry,
            origin_repo="acme/api",
        )
        assert outcome.recorded is True
        loaded = registry.load()
        assert loaded.issue is not None
        assert loaded.issue.repo == "acme/web"
        assert loaded.issue.origin_repo == "acme/api"
        assert loaded.issue.url == "https://github.com/acme/web/issues/77"

    def test_resolve_close_issue_uses_full_url_for_transferred_issue(self, tmp_path):
        registry = IssueRegistry(tmp_path / ".gitpr" / "conf" / "issue.yml")
        registry.record(
            RegisteredIssue(
                repo="acme/web",
                number=77,
                title="Fix bug",
                url="https://github.com/acme/web/issues/77",
                created_at="2026-12-19T10:00:00",
                provider="github",
                origin_repo="acme/api",
            )
        )
        source_ref = RepoRef(raw="acme/api", workspace="acme", name="api", provider="github")
        provider = MagicMock()
        provider.get_issue.return_value = IssueInfo(
            number=77,
            title="Fix bug",
            url="https://github.com/acme/web/issues/77",
            state="open",
            is_open=True,
        )
        provider.closing_line_for_url.return_value = (
            "close https://github.com/acme/web/issues/77"
        )

        outcome = resolve_close_issue(
            provider,
            registry,
            source_ref,
            flags=CloseIssueFlags(accept=True),
        )
        assert outcome.decision is not None
        assert outcome.decision.line == "close https://github.com/acme/web/issues/77"
        assert outcome.decision.url == "https://github.com/acme/web/issues/77"
        # Must query the destination repo, not the source repo.
        queried_repo = provider.get_issue.call_args.args[0]
        assert queried_repo.display == "acme/web"

    def test_resolve_close_issue_still_skips_unrelated_repo(self, tmp_path):
        registry = IssueRegistry(tmp_path / ".gitpr" / "conf" / "issue.yml")
        registry.record(
            RegisteredIssue(
                repo="someone/else",
                number=5,
                title="Other",
                url="https://github.com/someone/else/issues/5",
                created_at="2026-12-19T10:00:00",
                provider="github",
                origin_repo=None,
            )
        )
        source_ref = RepoRef(raw="acme/api", workspace="acme", name="api", provider="github")
        provider = MagicMock()

        outcome = resolve_close_issue(
            provider,
            registry,
            source_ref,
            flags=CloseIssueFlags(accept=True),
        )
        assert outcome.skipped_reason == "other-repo"
        provider.get_issue.assert_not_called()

    def test_insert_close_line_deduplicates_full_url(self):
        url = "https://github.com/acme/web/issues/77"
        decision = CloseIssueDecision(
            number=77, title="Fix bug", line=f"close {url}", url=url
        )
        body = f"Summary\n\nCloses {url}"
        assert has_closing_reference(body, 77, url=url) is True
        assert insert_close_line(body, decision) == body
        assert insert_close_line("Summary", decision) == f"Summary\n\nclose {url}"
