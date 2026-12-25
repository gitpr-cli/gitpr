"""Unit tests for native GitHub sub-issues, Projects v2 cleanup, and IssueApp wiring."""

import asyncio
import unittest
from unittest.mock import MagicMock, patch

from textual.containers import Vertical
from textual.widgets import Input, Switch

from src.infrastructure.scm.azure_devops_provider import AzureDevOpsProvider
from src.infrastructure.scm.base import (
    IssueRequest,
    IssueResult,
    RepoRef,
    ScmNotSupportedError,
    ScmProviderError,
    TransferTargetRepo,
)
from src.infrastructure.scm.github_provider import GitHubProvider, parse_issue_url
from src.ui.issue_app import IssueApp

REPO_REF = RepoRef(raw="natanfiuza/gitpr", workspace="natanfiuza", name="gitpr", provider="github")
PARENT_REF = RepoRef(raw="other/repo", workspace="other", name="repo", provider="github")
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

    def test_add_sub_issue_cross_repo_resolves_parent_in_parent_repo(self):
        with patch.object(self.provider, "_request") as req:
            req.side_effect = [
                _response(200, {"data": {"repository": {"issue": {"id": "I_PARENT"}}}}),
                _response(200, {"data": {"repository": {"issue": {"id": "I_CHILD"}}}}),
                _response(200, {"data": {"addSubIssue": {"subIssue": {"number": 102}}}}),
            ]
            self.provider.add_sub_issue(
                REPO_REF, parent_number=100, child_number=102, parent_repo=PARENT_REF
            )

        parent_lookup = req.call_args_list[0].kwargs["json"]["variables"]
        child_lookup = req.call_args_list[1].kwargs["json"]["variables"]
        self.assertEqual(parent_lookup, {"owner": "other", "name": "repo", "number": 100})
        self.assertEqual(
            child_lookup, {"owner": "natanfiuza", "name": "gitpr", "number": 102}
        )
        self.assertEqual(
            req.call_args_list[2].kwargs["json"]["variables"],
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


class TestParseIssueUrl(unittest.TestCase):
    def test_parses_plain_and_decorated_github_issue_urls(self):
        repo, number = parse_issue_url("https://github.com/other/repo/issues/14387")
        self.assertEqual(repo.display, "other/repo")
        self.assertEqual(repo.provider, "github")
        self.assertEqual(number, 14387)

        repo, number = parse_issue_url(
            "  https://www.github.com/acme/tools/issues/55/?tab=x#issuecomment-1  "
        )
        self.assertEqual(repo.display, "acme/tools")
        self.assertEqual(number, 55)

    def test_rejects_non_github_or_malformed_urls(self):
        for url in (
            "",
            "https://gitlab.com/group/proj/-/issues/12",
            "https://github.com/other/repo/pull/12",
            "https://github.com/other/repo/issues/0",
            "https://github.com/other/repo/issues/abc",
            "https://github.com/other/issues/12",
            "not a url",
        ):
            self.assertIsNone(parse_issue_url(url), msg=url)


class TestIssueAppSubIssueForm(unittest.TestCase):
    """The opt-in Create as Sub-issue switch in the issue form."""

    def _make_app(self, provider, parent_issue=None):
        return IssueApp(
            issue_data={"titulo": "Sub", "corpo": "Body"},
            repo_info="natanfiuza/gitpr",
            github_token=TOKEN,
            provider=provider,
            repo_ref=REPO_REF,
            record_in_registry=False,
            parent_issue=parent_issue,
        )

    @staticmethod
    def _provider():
        provider = MagicMock()
        provider.name = "github"
        provider.create_issue.return_value = IssueResult(
            id=10,
            url="https://github.com/natanfiuza/gitpr/issues/10",
            number=10,
            provider="github",
        )
        return provider

    def test_form_shows_only_title_and_body_when_switch_is_disabled(self):
        provider = self._provider()
        with (
            patch("src.ui.issue_app.resolve_issue_subissue_enabled", return_value=False),
            patch("src.ui.issue_app.resolve_issue_transfer_enabled", return_value=False),
        ):
            app = self._make_app(provider)

            async def scenario():
                async with app.run_test() as pilot:
                    await pilot.pause()
                    self.assertEqual(list(app.query("#create_sub_issue")), [])
                    self.assertEqual(list(app.query("#parent_issue")), [])
                    self.assertEqual(list(app.query("#parent_issue_box")), [])

            asyncio.run(scenario())

    def test_switch_is_off_and_hides_the_parent_field_until_turned_on(self):
        provider = self._provider()
        with patch("src.ui.issue_app.resolve_issue_subissue_enabled", return_value=True):
            app = self._make_app(provider)

            async def scenario():
                async with app.run_test() as pilot:
                    await pilot.pause()
                    switch = app.query_one("#create_sub_issue", Switch)
                    box = app.query_one("#parent_issue_box", Vertical)
                    self.assertFalse(switch.value)
                    self.assertFalse(box.display)
                    switch.value = True
                    await pilot.pause()
                    self.assertTrue(box.display)

            asyncio.run(scenario())

    def test_parent_flag_turns_the_switch_on_and_prefills_the_field(self):
        provider = self._provider()
        with patch("src.ui.issue_app.resolve_issue_subissue_enabled", return_value=True):
            app = self._make_app(provider, parent_issue=14387)

            async def scenario():
                async with app.run_test() as pilot:
                    await pilot.pause()
                    self.assertTrue(app.query_one("#create_sub_issue", Switch).value)
                    self.assertTrue(
                        app.query_one("#parent_issue_box", Vertical).display
                    )
                    self.assertEqual(
                        app.query_one("#parent_issue", Input).value, "14387"
                    )

            asyncio.run(scenario())

    def test_parent_flag_still_links_when_the_config_switch_is_disabled(self):
        provider = self._provider()
        with (
            patch("src.ui.issue_app.resolve_issue_subissue_enabled", return_value=False),
            patch("src.ui.issue_app.resolve_issue_transfer_enabled", return_value=False),
            patch("src.metrics.log_command_metric"),
        ):
            app = self._make_app(provider, parent_issue=14387)

            async def scenario():
                async with app.run_test() as pilot:
                    await pilot.pause()
                    self.assertEqual(list(app.query("#create_sub_issue")), [])
                    self.assertTrue(
                        app.query_one("#parent_issue_box", Vertical).display
                    )
                    self.assertEqual(
                        app.query_one("#parent_issue", Input).value, "14387"
                    )
                    app.action_create_issue()
                    await pilot.pause()

            asyncio.run(scenario())

        provider.add_sub_issue.assert_called_once_with(REPO_REF, 14387, 10)
        self.assertIn("Linked as sub-issue of #14387", app.final_message)

    def test_switch_off_creates_without_linking(self):
        provider = self._provider()
        with (
            patch("src.ui.issue_app.resolve_issue_subissue_enabled", return_value=True),
            patch("src.ui.issue_app.resolve_issue_transfer_enabled", return_value=False),
            patch("src.metrics.log_command_metric"),
        ):
            app = self._make_app(provider)

            async def scenario():
                async with app.run_test() as pilot:
                    await pilot.pause()
                    app.action_create_issue()
                    await pilot.pause()

            asyncio.run(scenario())

        provider.add_sub_issue.assert_not_called()
        self.assertNotIn("⚠️", app.final_message)

    def test_switch_on_with_invalid_parent_creates_with_warning(self):
        provider = self._provider()
        with (
            patch("src.ui.issue_app.resolve_issue_subissue_enabled", return_value=True),
            patch("src.ui.issue_app.resolve_issue_transfer_enabled", return_value=False),
            patch("src.metrics.log_command_metric"),
        ):
            app = self._make_app(provider)

            async def scenario():
                async with app.run_test() as pilot:
                    await pilot.pause()
                    app.query_one("#create_sub_issue", Switch).value = True
                    await pilot.pause()
                    app.query_one("#parent_issue", Input).value = "abc"
                    await pilot.pause()
                    app.action_create_issue()
                    await pilot.pause()

            asyncio.run(scenario())

        provider.create_issue.assert_called_once()
        provider.add_sub_issue.assert_not_called()
        self.assertIn("⚠️", app.final_message)
        self.assertIn("created without the link", app.final_message)

    def test_switch_on_with_valid_parent_links(self):
        provider = self._provider()
        with (
            patch("src.ui.issue_app.resolve_issue_subissue_enabled", return_value=True),
            patch("src.ui.issue_app.resolve_issue_transfer_enabled", return_value=False),
            patch("src.metrics.log_command_metric"),
        ):
            app = self._make_app(provider)

            async def scenario():
                async with app.run_test() as pilot:
                    await pilot.pause()
                    app.query_one("#create_sub_issue", Switch).value = True
                    await pilot.pause()
                    app.query_one("#parent_issue", Input).value = "#14387"
                    await pilot.pause()
                    app.action_create_issue()
                    await pilot.pause()

            asyncio.run(scenario())

        provider.add_sub_issue.assert_called_once_with(REPO_REF, 14387, 10)
        self.assertIn("Linked as sub-issue of #14387", app.final_message)


class TestIssueAppCrossRepoParent(unittest.TestCase):
    """Parent issue URL from another repository: link there, skip transfer modal."""

    @staticmethod
    def _provider():
        provider = MagicMock()
        provider.name = "github"
        provider.create_issue.return_value = IssueResult(
            id=10,
            url="https://github.com/natanfiuza/gitpr/issues/10",
            number=10,
            provider="github",
        )
        provider.list_transferable_repos.return_value = [
            TransferTargetRepo(
                id="R_1",
                full_name="other/repo",
                owner="other",
                name="repo",
                provider="github",
            )
        ]
        return provider

    def _make_app(self, provider, parent_issue=None):
        return IssueApp(
            issue_data={"titulo": "Sub", "corpo": "Body"},
            repo_info="natanfiuza/gitpr",
            github_token=TOKEN,
            provider=provider,
            repo_ref=REPO_REF,
            record_in_registry=False,
            parent_issue=parent_issue,
        )

    def test_cross_repo_parent_url_links_and_skips_transfer_modal(self):
        provider = self._provider()
        with (
            patch("src.ui.issue_app.resolve_issue_subissue_enabled", return_value=True),
            patch("src.ui.issue_app.resolve_issue_transfer_enabled", return_value=True),
            patch("src.ui.issue_app.TransferIssueScreen") as screen_cls,
            patch("src.metrics.log_command_metric"),
        ):
            app = self._make_app(provider)

            async def scenario():
                async with app.run_test() as pilot:
                    await pilot.pause()
                    app.query_one("#create_sub_issue", Switch).value = True
                    await pilot.pause()
                    app.query_one("#parent_issue", Input).value = (
                        "https://github.com/other/repo/issues/14387"
                    )
                    await pilot.pause()
                    app.action_create_issue()
                    await pilot.pause()

            asyncio.run(scenario())

        provider.list_transferable_repos.assert_not_called()
        screen_cls.assert_not_called()
        args, kwargs = provider.add_sub_issue.call_args
        self.assertEqual(args, (REPO_REF, 14387, 10))
        self.assertEqual(kwargs["parent_repo"].display, "other/repo")
        self.assertIn("Linked as sub-issue of other/repo#14387", app.final_message)

    def test_cross_repo_parent_skips_transfer_even_when_linking_fails(self):
        provider = self._provider()
        provider.add_sub_issue.side_effect = ScmProviderError("github", 404, "Not found")
        with (
            patch("src.ui.issue_app.resolve_issue_subissue_enabled", return_value=True),
            patch("src.ui.issue_app.resolve_issue_transfer_enabled", return_value=True),
            patch("src.ui.issue_app.TransferIssueScreen") as screen_cls,
            patch("src.metrics.log_command_metric"),
        ):
            app = self._make_app(provider)

            async def scenario():
                async with app.run_test() as pilot:
                    await pilot.pause()
                    app.query_one("#create_sub_issue", Switch).value = True
                    await pilot.pause()
                    app.query_one("#parent_issue", Input).value = (
                        "https://github.com/other/repo/issues/14387"
                    )
                    await pilot.pause()
                    app.action_create_issue()
                    await pilot.pause()

            asyncio.run(scenario())

        screen_cls.assert_not_called()
        self.assertIn(
            "failed to link as sub-issue of other/repo#14387", app.final_message
        )

    def test_same_repo_parent_url_still_offers_transfer_modal(self):
        provider = self._provider()
        with (
            patch("src.ui.issue_app.resolve_issue_subissue_enabled", return_value=True),
            patch("src.ui.issue_app.resolve_issue_transfer_enabled", return_value=True),
            patch("src.ui.issue_app.TransferIssueScreen") as screen_cls,
            patch("src.metrics.log_command_metric"),
        ):
            app = self._make_app(provider)

            async def scenario():
                async with app.run_test() as pilot:
                    await pilot.pause()
                    app.query_one("#create_sub_issue", Switch).value = True
                    await pilot.pause()
                    app.query_one("#parent_issue", Input).value = (
                        "https://github.com/natanfiuza/gitpr/issues/14387"
                    )
                    await pilot.pause()
                    app.action_create_issue()
                    await pilot.pause()

            asyncio.run(scenario())

        screen_cls.assert_called_once()
        provider.add_sub_issue.assert_not_called()
        self.assertIsNone(app._pending_parent_repo)

    def test_invalid_url_creates_with_warning(self):
        provider = self._provider()
        with (
            patch("src.ui.issue_app.resolve_issue_subissue_enabled", return_value=True),
            patch("src.ui.issue_app.resolve_issue_transfer_enabled", return_value=False),
            patch("src.metrics.log_command_metric"),
        ):
            app = self._make_app(provider)

            async def scenario():
                async with app.run_test() as pilot:
                    await pilot.pause()
                    app.query_one("#create_sub_issue", Switch).value = True
                    await pilot.pause()
                    app.query_one("#parent_issue", Input).value = (
                        "https://gitlab.com/group/proj/-/issues/12"
                    )
                    await pilot.pause()
                    app.action_create_issue()
                    await pilot.pause()

            asyncio.run(scenario())

        provider.add_sub_issue.assert_not_called()
        self.assertIn("created without the link", app.final_message)

    def test_invalid_url_keeps_transfer_modal_available(self):
        provider = self._provider()
        with (
            patch("src.ui.issue_app.resolve_issue_subissue_enabled", return_value=True),
            patch("src.ui.issue_app.resolve_issue_transfer_enabled", return_value=True),
            patch("src.ui.issue_app.TransferIssueScreen") as screen_cls,
            patch("src.metrics.log_command_metric"),
        ):
            app = self._make_app(provider)

            async def scenario():
                async with app.run_test() as pilot:
                    await pilot.pause()
                    app.query_one("#create_sub_issue", Switch).value = True
                    await pilot.pause()
                    app.query_one("#parent_issue", Input).value = "https://example.com/x"
                    await pilot.pause()
                    app.action_create_issue()
                    await pilot.pause()

            asyncio.run(scenario())

        screen_cls.assert_called_once()
        provider.add_sub_issue.assert_not_called()

    def test_parent_flag_accepts_an_issue_url(self):
        provider = self._provider()
        url = "https://github.com/other/repo/issues/55"
        with (
            patch("src.ui.issue_app.resolve_issue_subissue_enabled", return_value=True),
            patch("src.ui.issue_app.resolve_issue_transfer_enabled", return_value=True),
            patch("src.ui.issue_app.TransferIssueScreen") as screen_cls,
            patch("src.metrics.log_command_metric"),
        ):
            app = self._make_app(provider, parent_issue=url)

            async def scenario():
                async with app.run_test() as pilot:
                    await pilot.pause()
                    self.assertTrue(app.query_one("#create_sub_issue", Switch).value)
                    self.assertEqual(app.query_one("#parent_issue", Input).value, url)
                    app.action_create_issue()
                    await pilot.pause()

            asyncio.run(scenario())

        screen_cls.assert_not_called()
        args, kwargs = provider.add_sub_issue.call_args
        self.assertEqual(args, (REPO_REF, 55, 10))
        self.assertEqual(kwargs["parent_repo"].display, "other/repo")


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

    def test_parent_flag_accepts_an_issue_url(self):
        from click.testing import CliRunner

        from src.main import cli

        with patch("src.main.log_usage"):
            result = CliRunner().invoke(
                cli, ["--parent", "https://github.com/owner/repo/issues/123"]
            )
        self.assertEqual(result.exit_code, 2)
        self.assertIn("modifiers of --issue", result.output)

    def test_contextual_help_accepts_a_parent_url(self):
        from click.testing import CliRunner

        from src.main import cli

        with patch("src.main.log_usage"):
            result = CliRunner().invoke(
                cli,
                ["-h", "--parent", "https://github.com/owner/repo/issues/123"],
            )
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Link as a GitHub Sub-issue (--parent)", result.output)


if __name__ == "__main__":
    unittest.main()
