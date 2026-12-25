"""Unit tests for native GitHub sub-issues, Projects v2 cleanup, and IssueApp wiring."""

import unittest
from unittest.mock import MagicMock, patch

from src.infrastructure.scm.azure_devops_provider import AzureDevOpsProvider
from src.infrastructure.scm.base import (
    IssueRequest,
    IssueResult,
    RepoRef,
    ScmNotSupportedError,
    ScmProviderError,
)
from src.infrastructure.scm.github_provider import GitHubProvider
from src.ui.issue_app import IssueApp

REPO_REF = RepoRef(raw="natanfiuza/gitpr", workspace="natanfiuza", name="gitpr", provider="github")
TOKEN = "ghp_faketoken"


def _response(status_code, json_data=None):
    resp = MagicMock()
    resp.status_code = status_code
    resp.json.return_value = json_data
    resp.text = ""
    return resp


class TestGitHubSubIssues(unittest.TestCase):
    def setUp(self):
        self.provider = GitHubProvider(token=TOKEN)

    def test_create_issue_without_labels_omits_labels_key(self):
        with patch.object(self.provider, "_request") as req:
            req.return_value = _response(
                201, {"number": 42, "html_url": "https://github.com/natanfiuza/gitpr/issues/42"}
            )
            res = self.provider.create_issue(
                REPO_REF, IssueRequest(title="Bug", description="Desc")
            )
        self.assertEqual(res.number, 42)
        sent_json = req.call_args.kwargs["json"]
        self.assertEqual(sent_json, {"title": "Bug", "body": "Desc"})

    def test_create_issue_with_labels_sends_labels(self):
        with patch.object(self.provider, "_request") as req:
            req.return_value = _response(
                201, {"number": 43, "html_url": "https://github.com/natanfiuza/gitpr/issues/43"}
            )
            self.provider.create_issue(
                REPO_REF,
                IssueRequest(title="Feat", description="Desc", labels=("enhancement",)),
            )
        sent_json = req.call_args.kwargs["json"]
        self.assertEqual(sent_json["labels"], ["enhancement"])

    def test_add_sub_issue_resolves_nodes_and_runs_mutation(self):
        with patch.object(self.provider, "_request") as req:
            req.side_effect = [
                _response(200, {"data": {"repository": {"issue": {"id": "I_PARENT"}}}}),
                _response(200, {"data": {"repository": {"issue": {"id": "I_CHILD"}}}}),
                _response(200, {"data": {"addSubIssue": {"subIssue": {"number": 102}}}}),
            ]
            self.provider.add_sub_issue(REPO_REF, parent_number=100, child_number=102)

        self.assertEqual(req.call_count, 3)
        mutation_payload = req.call_args_list[2].kwargs["json"]
        self.assertIn("addSubIssue", mutation_payload["query"])
        self.assertEqual(
            mutation_payload["variables"],
            {"issueId": "I_PARENT", "subIssueId": "I_CHILD"},
        )

    def test_add_sub_issue_raises_404_when_parent_missing(self):
        with patch.object(self.provider, "_request") as req:
            req.return_value = _response(200, {"data": {"repository": {"issue": None}}})
            with self.assertRaises(ScmProviderError) as ctx:
                self.provider.add_sub_issue(REPO_REF, parent_number=999, child_number=102)
        self.assertEqual(ctx.exception.http_status, 404)

    def test_remove_issue_from_projects_deletes_all_items(self):
        with patch.object(self.provider, "_request") as req:
            req.side_effect = [
                _response(
                    200,
                    {
                        "data": {
                            "repository": {
                                "issue": {
                                    "projectItems": {
                                        "nodes": [
                                            {"id": "PVTI_1", "project": {"id": "PVT_21"}},
                                            {"id": "PVTI_2", "project": {"id": "PVT_35"}},
                                        ]
                                    }
                                }
                            }
                        }
                    },
                ),
                _response(200, {"data": {"deleteProjectV2Item": {"deletedItemId": "PVTI_1"}}}),
                _response(200, {"data": {"deleteProjectV2Item": {"deletedItemId": "PVTI_2"}}}),
            ]
            removed = self.provider.remove_issue_from_projects(REPO_REF, number=102)

        self.assertEqual(removed, 2)
        self.assertEqual(req.call_count, 3)
        self.assertEqual(
            req.call_args_list[1].kwargs["json"]["variables"],
            {"projectId": "PVT_21", "itemId": "PVTI_1"},
        )
        self.assertEqual(
            req.call_args_list[2].kwargs["json"]["variables"],
            {"projectId": "PVT_35", "itemId": "PVTI_2"},
        )

    def test_remove_issue_from_projects_paginates_all_items(self):
        with patch.object(self.provider, "_request") as req:
            req.side_effect = [
                _response(
                    200,
                    {
                        "data": {
                            "repository": {
                                "issue": {
                                    "projectItems": {
                                        "nodes": [
                                            {"id": "PVTI_1", "project": {"id": "PVT_1"}}
                                        ],
                                        "pageInfo": {
                                            "hasNextPage": True,
                                            "endCursor": "CUR1",
                                        },
                                    }
                                }
                            }
                        }
                    },
                ),
                _response(
                    200,
                    {
                        "data": {
                            "repository": {
                                "issue": {
                                    "projectItems": {
                                        "nodes": [
                                            {"id": "PVTI_2", "project": {"id": "PVT_2"}}
                                        ],
                                        "pageInfo": {
                                            "hasNextPage": False,
                                            "endCursor": None,
                                        },
                                    }
                                }
                            }
                        }
                    },
                ),
                _response(200, {"data": {"deleteProjectV2Item": {"deletedItemId": "PVTI_1"}}}),
                _response(200, {"data": {"deleteProjectV2Item": {"deletedItemId": "PVTI_2"}}}),
            ]
            removed = self.provider.remove_issue_from_projects(REPO_REF, number=102)

        self.assertEqual(removed, 2)
        self.assertEqual(req.call_count, 4)
        self.assertEqual(req.call_args_list[1].kwargs["json"]["variables"]["after"], "CUR1")

    def test_remove_issue_from_projects_returns_zero_when_empty(self):
        with patch.object(self.provider, "_request") as req:
            req.return_value = _response(
                200, {"data": {"repository": {"issue": {"projectItems": {"nodes": []}}}}}
            )
            removed = self.provider.remove_issue_from_projects(REPO_REF, number=102)
        self.assertEqual(removed, 0)
        self.assertEqual(req.call_count, 1)

    def test_list_open_issues_excludes_pull_requests(self):
        with patch.object(self.provider, "_request") as req:
            req.return_value = _response(
                200,
                [
                    {"number": 10, "title": "Epic", "html_url": "u1", "state": "open"},
                    {
                        "number": 11,
                        "title": "PR",
                        "html_url": "u2",
                        "state": "open",
                        "pull_request": {"url": "..."},
                    },
                ],
            )
            issues = self.provider.list_open_issues(REPO_REF)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].number, 10)
        self.assertEqual(issues[0].title, "Epic")

    def test_non_github_provider_raises_not_supported(self):
        ado = AzureDevOpsProvider(token="pat", organization="org", project="proj")
        with self.assertRaises(ScmNotSupportedError):
            ado.add_sub_issue(REPO_REF, 1, 2)
        with self.assertRaises(ScmNotSupportedError):
            ado.remove_issue_from_projects(REPO_REF, 2)
        with self.assertRaises(ScmNotSupportedError):
            ado.list_open_issues(REPO_REF)


class TestIssueAppSubIssues(unittest.TestCase):
    def test_link_sub_issue_and_remove_from_projects(self):
        provider = MagicMock()
        provider.remove_issue_from_projects.side_effect = [2, 0]
        app = IssueApp(
            issue_data={"titulo": "Sub", "corpo": "Body"},
            repo_info="natanfiuza/gitpr",
            github_token=TOKEN,
            provider=provider,
            repo_ref=REPO_REF,
            record_in_registry=False,
            parent_issue=14387,
            remove_from_projects=True,
            project_cleanup_delay=0.0,
        )
        app.final_message = "Created"
        result = IssueResult(id=10, url="https://github.com/natanfiuza/gitpr/issues/10", number=10, provider="github")

        app._finalize_created_issue(result, "Sub")

        provider.add_sub_issue.assert_called_once_with(REPO_REF, 14387, 10)
        self.assertEqual(provider.remove_issue_from_projects.call_count, 2)
        self.assertIn("#14387", app.final_message)
        self.assertIn("2", app.final_message)

    def test_link_sub_issue_degrades_gracefully_on_provider_error(self):
        provider = MagicMock()
        provider.add_sub_issue.side_effect = ScmProviderError("github", 404, "Not found")
        app = IssueApp(
            issue_data={"titulo": "Sub", "corpo": "Body"},
            repo_info="natanfiuza/gitpr",
            github_token=TOKEN,
            provider=provider,
            repo_ref=REPO_REF,
            record_in_registry=False,
            parent_issue=999,
        )
        app.final_message = "Created"
        result = IssueResult(id=10, url="https://github.com/natanfiuza/gitpr/issues/10", number=10, provider="github")

        app._finalize_created_issue(result, "Sub")

        self.assertIn("⚠️", app.final_message)
        self.assertIn("#999", app.final_message)

    def test_cleanup_runs_even_when_linking_fails(self):
        provider = MagicMock()
        provider.add_sub_issue.side_effect = ScmProviderError("github", 404, "Not found")
        provider.remove_issue_from_projects.side_effect = [1, 0]
        app = IssueApp(
            issue_data={"titulo": "Sub", "corpo": "Body"},
            repo_info="natanfiuza/gitpr",
            github_token=TOKEN,
            provider=provider,
            repo_ref=REPO_REF,
            record_in_registry=False,
            parent_issue=999,
            remove_from_projects=True,
            project_cleanup_delay=0.0,
        )
        app.final_message = "Created"
        result = IssueResult(id=10, url="https://github.com/natanfiuza/gitpr/issues/10", number=10, provider="github")

        app._finalize_created_issue(result, "Sub")

        self.assertEqual(provider.remove_issue_from_projects.call_count, 2)
        self.assertIn("failed to link as sub-issue of #999", app.final_message)
        self.assertIn("Removed from 1 Project board(s).", app.final_message)

    def test_cleanup_failure_reports_its_own_warning(self):
        provider = MagicMock()
        provider.remove_issue_from_projects.side_effect = ScmProviderError("github", 500, "Boom")
        app = IssueApp(
            issue_data={"titulo": "Sub", "corpo": "Body"},
            repo_info="natanfiuza/gitpr",
            github_token=TOKEN,
            provider=provider,
            repo_ref=REPO_REF,
            record_in_registry=False,
            parent_issue=14387,
            remove_from_projects=True,
            project_cleanup_delay=0.0,
        )
        app.final_message = "Created"
        result = IssueResult(id=10, url="https://github.com/natanfiuza/gitpr/issues/10", number=10, provider="github")

        app._finalize_created_issue(result, "Sub")

        self.assertIn("Linked as sub-issue of #14387", app.final_message)
        self.assertIn("failed to remove from Project boards", app.final_message)
        self.assertNotIn("failed to link", app.final_message)


class TestSubIssueCliValidation(unittest.TestCase):
    def test_parent_without_issue_is_usage_error(self):
        from click.testing import CliRunner

        from src.main import cli

        with patch("src.main.log_usage"):
            result = CliRunner().invoke(cli, ["--parent", "123"])
        self.assertEqual(result.exit_code, 2)
        self.assertIn("modifiers of --issue", result.output)

    def test_remove_from_projects_without_issue_is_usage_error(self):
        from click.testing import CliRunner

        from src.main import cli

        with patch("src.main.log_usage"):
            result = CliRunner().invoke(cli, ["--remove-from-projects"])
        self.assertEqual(result.exit_code, 2)
        self.assertIn("modifiers of --issue", result.output)

    def test_contextual_help_for_parent_flag(self):
        from click.testing import CliRunner

        from src.main import cli

        with patch("src.main.log_usage"):
            result = CliRunner().invoke(cli, ["-h", "--parent", "123"])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Link as a GitHub Sub-issue (--parent)", result.output)


if __name__ == "__main__":
    unittest.main()
