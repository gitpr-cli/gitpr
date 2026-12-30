"""Tests for the MCP server module.

Covers tool functions, the output patching system, and the safe-call wrapper.
"""

import asyncio
import inspect
import io
import json
import os
import shutil
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

import click

# Import after patching checks — the mcp_server module does not call
# _patch_output() at import time (only inside main()), so importing is safe.
from src import mcp_server
from src.application.use_cases.create_baseline import build_manifest
from src.domain.baseline import set_active_baseline, snippet_hash
from src.domain.finding.finding_types import NormalizedFinding
from src.domain.policy import set_active_policy
from src.fix.apply_fix import FixError
from src.fix.patch_provenance import (
    FindingRef,
    PatchCandidate,
    PatchProvenance,
    PatchSafety,
)
from src.infrastructure.baseline.local_baseline_repository import write_manifest


def _call_tool(fn, *args, **kwargs):
    """Run an _offload-wrapped (async) MCP tool and return its result."""
    return asyncio.run(fn(*args, **kwargs))


class TestSafeCall(unittest.TestCase):
    """Tests for the _safe_call wrapper."""

    def test_returns_value_on_success(self):
        """_safe_call returns the function's return value."""
        result = mcp_server._safe_call(lambda: 42)
        self.assertEqual(result, 42)

    def test_returns_none_on_system_exit(self):
        """_safe_call catches SystemExit and returns None."""
        def boom():
            raise SystemExit(1)
        result = mcp_server._safe_call(boom)
        self.assertIsNone(result)

    def test_returns_none_on_exception(self):
        """_safe_call catches any Exception and returns None."""
        def oops():
            raise ValueError("something broke")
        result = mcp_server._safe_call(oops)
        self.assertIsNone(result)


class TestOutputPatching(unittest.TestCase):
    """Tests for the _patch_output / _unpatch_output system."""

    def setUp(self):
        # Ensure we start unpatched
        mcp_server._unpatch_output()

    def tearDown(self):
        mcp_server._unpatch_output()

    def test_patch_replaces_stdout(self):
        """_patch_output replaces sys.stdout with _MCPStdout."""
        mcp_server._patch_output()
        self.assertIsInstance(sys.stdout, mcp_server._MCPStdout)

    def test_patch_redirects_write_to_stderr(self):
        """_MCPStdout.write sends text to stderr."""
        mcp_server._patch_output()
        with patch.object(sys.stderr, 'write') as mock_stderr:
            sys.stdout.write("hello")
            mock_stderr.assert_called_once_with("hello")

    def test_unpatch_restores_stdout(self):
        """_unpatch_output restores sys.stdout to a non-_MCPStdout object."""
        mcp_server._patch_output()
        self.assertIsInstance(sys.stdout, mcp_server._MCPStdout)
        mcp_server._unpatch_output()
        # After unpatch, stdout should no longer be our redirect wrapper.
        # Note: pytest may wrap sys.stdout in an EncodedFile, so we just
        # verify the _MCPStdout wrapper is gone.
        self.assertNotIsInstance(sys.stdout, mcp_server._MCPStdout)

    def test_patch_neutralises_sys_exit(self):
        """After patching, sys.exit raises SystemExit instead of terminating."""
        mcp_server._patch_output()
        with self.assertRaises(SystemExit):
            sys.exit(1)

    def test_unpatch_restores_sys_exit(self):
        """After unpatched, sys.exit behaves normally."""
        mcp_server._patch_output()
        mcp_server._unpatch_output()
        # sys.exit should be the original (would really exit, but we can check identity)
        self.assertIs(sys.exit, mcp_server._original_exit)

    def test_patch_silent_discards_output(self):
        """Silent mode (CLI --tool) drops stdout writes and click output."""
        mcp_server._patch_output(silent=True)
        try:
            with patch.object(sys.stderr, "write") as mock_stderr:
                sys.stdout.write("spinner noise")
                sys.stdout.flush()
                click.secho("cache hint", fg="green")
                mock_stderr.assert_not_called()
        finally:
            mcp_server._unpatch_output()


class TestGitContextTool(unittest.TestCase):
    """Tests for the get_git_context MCP tool."""

    @patch("src.core.get_repo_name")
    @patch("src.core.get_current_branch")
    def test_returns_branch_and_repo(self, mock_branch, mock_repo):
        """Returns JSON with branch and repository info."""
        mock_branch.return_value = "feature/login"
        mock_repo.return_value = "natanfiuza/gitpr"

        result = json.loads(_call_tool(mcp_server.get_git_context))
        self.assertEqual(result["branch"], "feature/login")
        self.assertEqual(result["repository"], "natanfiuza/gitpr")

    @patch("src.core.get_repo_name")
    @patch("src.core.get_current_branch")
    def test_fallback_on_error(self, mock_branch, mock_repo):
        """Returns 'unknown' when git commands fail."""
        mock_branch.side_effect = Exception("git failed")
        mock_repo.side_effect = Exception("git failed")

        result = json.loads(_call_tool(mcp_server.get_git_context))
        self.assertEqual(result["branch"], "unknown")
        self.assertEqual(result["repository"], "unknown/repo")


class TestAnalyzeDiffTool(unittest.TestCase):
    """Tests for the analyze_diff MCP tool."""

    @patch("src.core.get_git_diff")
    def test_no_changes(self, mock_diff):
        """Returns no_changes status when there is no diff."""
        mock_diff.return_value = ""
        result = json.loads(_call_tool(mcp_server.analyze_diff))
        self.assertEqual(result["status"], "no_changes")

    @patch("src.core.get_git_diff")
    def test_with_changes(self, mock_diff):
        """Returns the diff content."""
        diff_content = "diff --git a/file.py b/file.py\n+print('hello')"
        mock_diff.return_value = diff_content
        result = json.loads(_call_tool(mcp_server.analyze_diff))
        self.assertEqual(result["status"], "changes_found")
        self.assertIn("diff --git a/file.py", result["diff"])


class TestLinterTool(unittest.TestCase):
    """Tests for the run_linter MCP tool."""

    @patch("src.linter_engine.parse_diff_and_lint")
    @patch("src.core.get_git_diff")
    def test_passes_when_no_errors(self, mock_diff, mock_lint):
        """Returns passed=True when linter finds no errors."""
        mock_diff.return_value = "+print('hello')"
        mock_lint.return_value = {"errors": [], "warnings": []}

        result = json.loads(_call_tool(mcp_server.run_linter))
        self.assertEqual(result["status"], "success")
        self.assertTrue(result["passed"])
        self.assertEqual(result["error_count"], 0)

    @patch("src.linter_engine.parse_diff_and_lint")
    @patch("src.core.get_git_diff")
    def test_fails_when_errors_exist(self, mock_diff, mock_lint):
        """Returns passed=False when errors are found."""
        mock_diff.return_value = "+console.log('debug')"
        mock_lint.return_value = {
            "errors": ["console.log() found on line 1"],
            "warnings": ["Consider adding a docstring"],
        }

        result = json.loads(_call_tool(mcp_server.run_linter))
        self.assertEqual(result["status"], "success")
        self.assertFalse(result["passed"])
        self.assertEqual(result["error_count"], 1)
        self.assertEqual(result["warning_count"], 1)

    @patch("src.core.get_git_diff")
    def test_empty_diff(self, mock_diff):
        """Returns no_changes when diff is empty."""
        mock_diff.return_value = ""
        result = json.loads(_call_tool(mcp_server.run_linter))
        self.assertEqual(result["status"], "no_changes")


class TestCommitMessageTool(unittest.TestCase):
    """Tests for the generate_commit_message MCP tool."""

    @patch.dict("os.environ", {"GITPR_COAUTHOR": "true"})
    @patch("src.core.generate_pr_content")
    @patch("src.core.get_git_diff")
    def test_generates_commit_message(self, mock_diff, mock_gen):
        """Returns a commit message on success."""
        mock_diff.return_value = "+print('hello')"
        mock_gen.return_value = {"commit_message": "feat: add hello world"}

        result = json.loads(_call_tool(mcp_server.generate_commit_message, provider="gemini"))
        self.assertEqual(result["status"], "success")
        self.assertEqual(
            result["commit_message"],
            "feat: add hello world\n\n\nCo-Authored-By: Gitpr-cli <gitpr@natanfiuza.dev.br>",
        )

    @patch("src.core.get_git_diff")
    def test_no_changes(self, mock_diff):
        """Returns no_changes when there is nothing to commit."""
        mock_diff.return_value = ""
        result = json.loads(_call_tool(mcp_server.generate_commit_message))
        self.assertEqual(result["status"], "no_changes")

    @patch.dict("os.environ", {"GITPR_COAUTHOR": "true"})
    @patch("src.core.generate_pr_content")
    @patch("src.core.get_git_diff")
    def test_uses_provided_diff(self, mock_diff, mock_gen):
        """Uses the provided diff_text when given."""
        mock_gen.return_value = {"commit_message": "fix: critical bug"}
        custom_diff = "diff --git a/x.py b/x.py\n-foo\n+bar"

        result = json.loads(_call_tool(
            mcp_server.generate_commit_message,
            provider="deepseek", diff_text=custom_diff
        ))
        mock_diff.assert_not_called()
        self.assertEqual(result["status"], "success")
        self.assertEqual(
            result["commit_message"],
            "fix: critical bug\n\n\nCo-Authored-By: Gitpr-cli <gitpr@natanfiuza.dev.br>",
        )

    @patch("src.core.generate_pr_content")
    @patch("src.core.get_git_diff")
    def test_handles_ai_failure(self, mock_diff, mock_gen):
        """Returns error status when AI fails."""
        mock_diff.return_value = "+some code"
        mock_gen.return_value = None

        result = json.loads(_call_tool(mcp_server.generate_commit_message))
        self.assertEqual(result["status"], "error")


class TestReviewCodeTool(unittest.TestCase):
    """Tests for the review_code MCP tool."""

    @patch("src.core.generate_pr_content")
    @patch("src.core.get_git_diff")
    def test_generates_review(self, mock_diff, mock_gen):
        """Returns a review on success."""
        mock_diff.return_value = "+new feature"
        mock_gen.return_value = {"review": "## Code Review\n\nLooks good!"}

        result = json.loads(_call_tool(mcp_server.review_code, provider="gemini"))
        self.assertEqual(result["status"], "success")
        self.assertIn("Code Review", result["review"])

    @patch("src.core.get_git_diff")
    def test_no_changes(self, mock_diff):
        """Returns no_changes when diff is empty."""
        mock_diff.return_value = ""
        result = json.loads(_call_tool(mcp_server.review_code))
        self.assertEqual(result["status"], "no_changes")


class TestPRDescriptionTool(unittest.TestCase):
    """Tests for the generate_pr_description MCP tool."""

    @patch("src.core.generate_pr_content")
    @patch("src.core.get_git_full_diff")
    def test_generates_pr(self, mock_diff, mock_gen):
        """Returns PR description and commit message."""
        mock_diff.return_value = "diff content"
        mock_gen.return_value = {
            "commit_message": "feat: new feature",
            "pr_description": "## Summary\n\nThis PR adds...",
        }

        result = json.loads(_call_tool(mcp_server.generate_pr_description, provider="deepseek"))
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["commit_message"], "feat: new feature")
        self.assertIn("Summary", result["pr_description"])


class TestListUnstagedFilesTool(unittest.TestCase):
    """Tests for the list_unstaged_files MCP tool."""

    @patch("src.core.get_unstaged_categorized")
    def test_returns_categorized_lists(self, mock_cat):
        """Returns JSON with new/modified/deleted lists and typed files array."""
        mock_cat.return_value = {
            "new": ["untracked.py"],
            "modified": ["edited.py", "changed.py"],
            "deleted": ["removed.py"],
        }
        result = json.loads(_call_tool(mcp_server.list_unstaged_files))
        self.assertEqual(result["status"], "changes_found")
        self.assertEqual(result["new"], ["untracked.py"])
        self.assertEqual(result["modified"], ["edited.py", "changed.py"])
        self.assertEqual(result["deleted"], ["removed.py"])
        self.assertEqual(result["total"], 4)
        # Verify unified files array with type labels
        expected_files = [
            {"path": "untracked.py", "type": "new"},
            {"path": "edited.py", "type": "modified"},
            {"path": "changed.py", "type": "modified"},
            {"path": "removed.py", "type": "deleted"},
        ]
        self.assertEqual(result["files"], expected_files)

    @patch("src.core.get_unstaged_categorized")
    def test_no_unstaged_files(self, mock_cat):
        """Returns no_changes when nothing is unstaged."""
        mock_cat.return_value = {"new": [], "modified": [], "deleted": []}
        result = json.loads(_call_tool(mcp_server.list_unstaged_files))
        self.assertEqual(result["status"], "no_changes")
        self.assertEqual(result["total"], 0)
        self.assertEqual(result["files"], [])

    @patch("src.core.get_unstaged_categorized")
    def test_handles_none_from_core(self, mock_cat):
        """Handles None return from core function gracefully."""
        mock_cat.return_value = None
        result = json.loads(_call_tool(mcp_server.list_unstaged_files))
        self.assertEqual(result["status"], "no_changes")
        self.assertEqual(result["new"], [])
        self.assertEqual(result["modified"], [])
        self.assertEqual(result["deleted"], [])


class TestAnalyzeUnstagedDiffTool(unittest.TestCase):
    """Tests for the analyze_unstaged_diff MCP tool."""

    @patch("src.core.get_unstaged_diff")
    def test_returns_unstaged_diff(self, mock_diff):
        """Returns only unstaged diff content."""
        mock_diff.return_value = "diff --git a/x.py b/x.py\n-old\n+new"
        result = json.loads(_call_tool(mcp_server.analyze_unstaged_diff))
        self.assertEqual(result["status"], "changes_found")
        self.assertIn("diff --git a/x.py", result["diff"])

    @patch("src.core.get_unstaged_diff")
    def test_no_unstaged_changes(self, mock_diff):
        """Returns no_changes when working tree is clean."""
        mock_diff.return_value = ""
        result = json.loads(_call_tool(mcp_server.analyze_unstaged_diff))
        self.assertEqual(result["status"], "no_changes")

    @patch("src.core.get_unstaged_diff")
    def test_handles_none_from_core(self, mock_diff):
        """Handles None return from core function gracefully."""
        mock_diff.return_value = None
        result = json.loads(_call_tool(mcp_server.analyze_unstaged_diff))
        self.assertEqual(result["status"], "no_changes")


class TestBlameTool(unittest.TestCase):
    """Tests for the analyze_blame MCP tool."""

    @patch("src.blame_engine.run_blame_analysis")
    def test_analyzes_blame(self, mock_blame):
        """Returns blame analysis entries."""
        mock_blame.return_value = [
            {"hash": "abc123", "classification": "ORIGIN", "message": "Initial commit"},
            {"hash": "def456", "classification": "REFACTORING", "message": "Refactor"},
        ]

        with patch.object(os.path, "exists", return_value=True):
            result = json.loads(_call_tool(
                mcp_server.analyze_blame,
                file_path="src/main.py",
                start_line="10",
                end_line="20",
            ))

        self.assertEqual(result["status"], "success")
        self.assertEqual(len(result["entries"]), 2)
        self.assertEqual(result["entries"][0]["classification"], "ORIGIN")

    def test_file_not_found(self):
        """Returns error when the file does not exist."""
        with patch.object(os.path, "exists", return_value=False):
            result = json.loads(_call_tool(
                mcp_server.analyze_blame,
                file_path="nonexistent.py",
                start_line="1",
                end_line="10",
            ))
        self.assertEqual(result["status"], "error")
        # Message is i18n-aware; just verify it contains the file path
        self.assertIn("nonexistent.py", result["message"])

    @patch("src.blame_engine.run_blame_analysis")
    def test_no_traceable_commits(self, mock_blame):
        """Returns no_data when no commits found."""
        mock_blame.return_value = None
        with patch.object(os.path, "exists", return_value=True):
            result = json.loads(_call_tool(
                mcp_server.analyze_blame,
                file_path="src/main.py",
                start_line="1",
                end_line="1",
            ))
        self.assertEqual(result["status"], "no_data")


class TestIssueTool(unittest.TestCase):
    """Tests for the generate_issue MCP tool."""

    @patch("src.issue_engine.generate_issue_content")
    @patch("src.core.get_git_diff")
    def test_generates_issue_from_diff(self, mock_diff, mock_gen):
        """Generates issue from diff context."""
        mock_diff.return_value = "+new feature"
        mock_gen.return_value = {
            "titulo": "Add user authentication",
            "corpo": "## What\n\n...\n## Why\n\n...",
        }

        result = json.loads(_call_tool(mcp_server.generate_issue, context_type="diff"))
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["title"], "Add user authentication")
        self.assertIn("What", result["body"])

    @patch("src.core.get_branch_history_text")
    @patch("src.issue_engine.generate_issue_content")
    def test_generates_issue_from_history(self, mock_gen, mock_history):
        """Generates epic issue from branch history."""
        mock_history.return_value = "history content"
        mock_gen.return_value = {
            "titulo": "Epic: Dashboard v2",
            "corpo": "## Context\n\n...",
        }

        result = json.loads(_call_tool(mcp_server.generate_issue, context_type="history"))
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["title"], "Epic: Dashboard v2")

    @patch("src.core.get_git_diff")
    def test_no_context(self, mock_diff):
        """Returns no_changes when no context is available."""
        mock_diff.return_value = ""
        result = json.loads(_call_tool(mcp_server.generate_issue))
        self.assertEqual(result["status"], "no_changes")


class TestFixCandidatesTool(unittest.TestCase):
    """Tests for the list_fix_candidates MCP tool — the read-only half of fix."""

    @staticmethod
    def _candidate(finding_id="FIX-001", safety=None, reason="safe"):
        """A real PatchCandidate, so patch_id and the payload are real too."""
        return PatchCandidate(
            finding=FindingRef(
                id=finding_id,
                file_path="src/app.py",
                line_start=2,
                line_end=2,
                severity="minor",
                category="style",
                message="greet() ignores its argument",
            ),
            diff_unified="--- a/src/app.py\n+++ b/src/app.py\n@@ -1 +1 @@\n-a\n+b\n",
            suggested_test="assert greet('x') == 'Hello, x'",
            confidence="high",
            safety=safety or PatchSafety.SAFE,
            safety_reason=reason,
            provenance=PatchProvenance(
                finding_id=finding_id,
                ai_provider="gemini",
                ai_model="gemini-pro-latest",
                prompt_version="1",
                generated_at="2026-09-13 12:00:00",
                gitpr_version="1.1.0",
            ),
        )

    def _invoke(self, candidates=(), finding_id="", settings=None):
        with patch("src.fix.apply_fix.resolve_review", return_value={"action_type": "review"}), \
             patch("src.fix.apply_fix.collect_candidates", return_value=tuple(candidates)) as collect, \
             patch("src.fix.apply_fix.apply_candidates") as apply, \
             patch("src.config.get_fix_settings", return_value=settings or {}):
            result = json.loads(_call_tool(mcp_server.list_fix_candidates, finding_id=finding_id))
        return result, collect, apply

    def test_lists_the_candidates_with_their_patch(self):
        """Every finding arrives with its diff, classification and id."""
        result, _collect, apply = self._invoke([self._candidate()])

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["finding_count"], 1)
        candidate = result["candidates"][0]
        self.assertEqual(candidate["finding_id"], "FIX-001")
        self.assertEqual(candidate["safety"], "safe")
        self.assertEqual(candidate["file_path"], "src/app.py")
        self.assertIn("+++ b/src/app.py", candidate["diff"])
        self.assertTrue(candidate["patch_id"].startswith("FIX-001-"))
        # The whole point of the tool: it reports, it never writes.
        apply.assert_not_called()

    def test_the_pipeline_runs_quiet(self):
        """stdout is the JSON-RPC stream — nothing may print into it."""
        _result, collect, _apply = self._invoke([self._candidate()])

        self.assertTrue(collect.call_args.kwargs["quiet"])

    def test_the_classification_settings_reach_the_pipeline(self):
        _result, collect, _apply = self._invoke(
            [self._candidate()],
            settings={"safe_max_lines_changed": 9, "safe_excluded_paths": ("docker/**",)},
        )

        self.assertEqual(collect.call_args.kwargs["max_lines_changed"], 9)
        self.assertEqual(collect.call_args.kwargs["excluded_paths"], ("docker/**",))

    def test_a_finding_id_narrows_the_answer(self):
        candidates = [self._candidate(), self._candidate("FIX-002")]
        result, _collect, _apply = self._invoke(candidates, finding_id="FIX-002")

        self.assertEqual(result["finding_count"], 1)
        self.assertEqual(result["candidates"][0]["finding_id"], "FIX-002")

    def test_an_unknown_finding_id_is_an_error(self):
        result, _collect, _apply = self._invoke([self._candidate()], finding_id="FIX-999")

        self.assertEqual(result["status"], "error")
        self.assertIn("FIX-999", result["message"])

    def test_a_missing_review_is_reported_as_an_error(self):
        with patch(
            "src.fix.apply_fix.resolve_review",
            side_effect=FixError("❌ No review found for acme/app on branch 'main'."),
        ):
            result = json.loads(_call_tool(mcp_server.list_fix_candidates))

        self.assertEqual(result["status"], "error")
        self.assertIn("No review found", result["message"])

    def test_a_review_without_findings_says_so(self):
        result, _collect, _apply = self._invoke([])

        self.assertEqual(result["status"], "no_data")
        self.assertIn("no finding", result["message"])


class TestRemoteReviewTool(unittest.TestCase):
    """Tests for the review_remote_pr MCP tool — the read-only face of review-pr."""

    @staticmethod
    def _result():
        from src.review.diff_source import DiffOrigin, DiffSource
        from src.review.remote_pr import ReviewRemotePrResult

        return ReviewRemotePrResult(
            pr_number=42,
            pr_url="https://github.com/owner/repo/pull/42",
            review="## Review\n\nThe argument is ignored.",
            diff_source=DiffSource(
                origin=DiffOrigin.REMOTE_PR,
                content="diff --git a/src/app.py b/src/app.py\n@@ -1 +1 @@\n-a\n+b\n",
                identifier="pr-42",
                pr_number=42,
                base_branch="main",
                head_branch="feature/login",
            ),
            linter_results={"errors": [], "warnings": []},
            warnings=["Large diff: processed in 2 batches (map-reduce)."],
        )

    def _invoke(self, pr_number="42", provider="", result=None, error=None, scm=None):
        pipeline = patch(
            "src.review.remote_pr.review_remote_pr",
            return_value=result if result is not None else self._result(),
            side_effect=error,
        )
        with pipeline as pipeline_mock, \
             patch.object(
                 mcp_server,
                 "_resolve_scm_target",
                 return_value=scm if scm is not None else (MagicMock(name="github"), MagicMock(), ""),
             ), \
             patch("src.config.get_ai_provider", return_value="gemini"), \
             patch("src.review.render.render_review_result") as render:
            answer = json.loads(
                _call_tool(mcp_server.review_remote_pr, pr_number=pr_number, provider=provider)
            )
        return answer, pipeline_mock, render

    def test_returns_the_review_of_the_pull_request(self):
        answer, _pipeline, _render = self._invoke()

        self.assertEqual(answer["status"], "success")
        self.assertEqual(answer["pr_number"], 42)
        self.assertEqual(answer["pr_url"], "https://github.com/owner/repo/pull/42")
        self.assertIn("The argument is ignored", answer["review"])

    def test_reports_where_the_diff_came_from(self):
        answer, _pipeline, _render = self._invoke()

        self.assertEqual(answer["origin"], "remote_pr")
        self.assertEqual(answer["head_branch"], "feature/login")
        self.assertEqual(answer["base_branch"], "main")

    def test_reports_the_linter_and_the_warnings(self):
        answer, _pipeline, _render = self._invoke()

        self.assertEqual(answer["linter"], {"errors": [], "warnings": []})
        self.assertIn("map-reduce", answer["warnings"][0])

    def test_never_publishes_on_the_pull_request(self):
        """Publishing stays an explicit CLI act, behind --post-comment."""
        _answer, pipeline, _render = self._invoke()

        self.assertFalse(pipeline.call_args.kwargs.get("post_comment", False))
        self.assertEqual(len(pipeline.call_args.args), 4)

    def test_never_writes_a_report(self):
        """Tools report; the .txt is the CLI's artefact."""
        _answer, _pipeline, render = self._invoke()
        render.assert_not_called()

    def test_the_number_reaches_the_pipeline(self):
        _answer, pipeline, _render = self._invoke(pr_number="42")
        self.assertEqual(pipeline.call_args.args[0], 42)

    def test_the_provider_override_reaches_the_pipeline(self):
        _answer, pipeline, _render = self._invoke(provider="deepseek")
        self.assertEqual(pipeline.call_args.args[3], "deepseek")

    def test_a_non_numeric_number_is_rejected_before_any_call(self):
        answer, pipeline, _render = self._invoke(pr_number="abc")

        self.assertEqual(answer["status"], "error")
        self.assertIn("abc", answer["message"])
        pipeline.assert_not_called()

    def test_an_unreviewable_pull_request_is_reported_as_an_error(self):
        from src.review.remote_pr import ReviewPrError

        answer, _pipeline, _render = self._invoke(error=ReviewPrError("Pull request #42 is not open (state: closed)."))

        self.assertEqual(answer["status"], "error")
        self.assertIn("not open", answer["message"])

    def test_a_forge_failure_is_reported_as_an_error(self):
        answer, _pipeline, _render = self._invoke(error=RuntimeError("connection reset"))

        self.assertEqual(answer["status"], "error")
        self.assertIn("connection reset", answer["message"])

    def test_an_unconfigured_forge_is_reported_as_an_error(self):
        answer, pipeline, _render = self._invoke(scm=(None, None, "Remote repository not identified."))

        self.assertEqual(answer["status"], "error")
        self.assertIn("Remote repository", answer["message"])
        pipeline.assert_not_called()


class TestBaselineStatusTool(unittest.TestCase):
    """The baseline as an IDE agent reads it: one call, no run, no write.

    The tool adds nothing to the answer — `baseline_summary` is where the facts
    are — so what is pinned here is the MCP layer's own promise: a JSON document
    on the wire, an error *reported* instead of raised into the JSON-RPC stream,
    and a baseline file that is still byte for byte what it was after the call.
    """

    def setUp(self):
        self.repo = tempfile.mkdtemp(prefix="gitpr_mcp_baseline_")
        self.addCleanup(shutil.rmtree, self.repo, ignore_errors=True)
        self._chdir(self.repo)

        # No configured path: the record resolves against the working directory,
        # which is how the server sees the repository it was started in.
        env = patch.dict(
            os.environ,
            {
                "GITPR_BASELINE_ENABLED": "true",
                "GITPR_BASELINE_PATH": "",
                "GITPR_BASELINE_ALLOW_LOCAL_OVERRIDES": "true",
            },
        )
        env.start()
        self.addCleanup(env.stop)
        for reset in (set_active_baseline, set_active_policy):
            self.addCleanup(reset, None)

    def _chdir(self, target):
        previous = os.getcwd()
        os.chdir(target)
        self.addCleanup(os.chdir, previous)

    def _write_baseline(self, count=2):
        """Two findings of one rule, recorded the way `baseline create` would."""
        findings = [
            NormalizedFinding(
                severity="error",
                category="security",
                file_path=f"src/module_{index}.py",
                line_start=10 + index,
                line_end=10 + index,
                message="AWS access key in source.",
                source="linter",
                rule_id="sec-aws-key",
                snippet_hash=snippet_hash("AWS_KEY = 'AKIAIOSFODNN7EXAMPLE'"),
            )
            for index in range(count)
        ]
        write_manifest(build_manifest(findings, repo_path=self.repo), self.repo)
        return findings

    def _path(self):
        return os.path.join(self.repo, ".gitpr", "baseline.json")

    def _read(self):
        with open(self._path(), "r", encoding="utf-8", errors="replace") as handle:
            return handle.read()

    def test_the_tool_answers_with_the_records_digest(self):
        """Counts, top rules and the checksum state, as one parseable document."""
        self._write_baseline()

        result = json.loads(_call_tool(mcp_server.get_baseline_status))

        self.assertEqual(result["status"], "success")
        self.assertTrue(result["exists"])
        self.assertTrue(result["usable"])
        self.assertEqual(result["checksum"], "ok")
        self.assertEqual(result["total"], 2)
        self.assertEqual(result["counts"]["existing"], 2)
        self.assertEqual(result["rules"], [{"rule_id": "sec-aws-key", "count": 2}])

    def test_the_resource_answers_the_same_digest(self):
        """The tool and the resource are one reading, so they cannot disagree."""
        self._write_baseline()

        resource = json.loads(mcp_server.get_baseline_summary())
        tool = json.loads(_call_tool(mcp_server.get_baseline_status))

        self.assertEqual(resource, tool)

    def test_a_repository_with_no_baseline_is_an_answer_not_an_error(self):
        """Absence is the common case for a new repository, and it is not a failure."""
        result = json.loads(_call_tool(mcp_server.get_baseline_status))

        self.assertEqual(result["status"], "success")
        self.assertFalse(result["exists"])
        self.assertEqual(result["total"], 0)
        self.assertEqual(result["checksum"], "absent")

    def test_a_failure_is_reported_and_never_raised(self):
        """The JSON-RPC stream has no room for a traceback."""
        with patch(
            "src.application.use_cases.baseline_summary.baseline_summary",
            side_effect=RuntimeError("boom"),
        ):
            result = json.loads(_call_tool(mcp_server.get_baseline_status))

        self.assertEqual(result["status"], "error")
        self.assertIn("boom", result["message"])

    def test_the_call_leaves_the_record_untouched(self):
        """Read-only means read-only: the file, and its neighbours, are untouched."""
        self._write_baseline()
        before = self._read()

        _call_tool(mcp_server.get_baseline_status)

        self.assertEqual(self._read(), before)
        self.assertFalse(os.path.exists(self._path() + ".tmp"))


class TestResources(unittest.TestCase):
    """Tests for MCP resources (skill templates)."""

    @patch("src.mcp_server._read_resource_file")
    def test_list_skills(self, mock_read):
        """list_skills returns all skill URIs."""
        result = json.loads(mcp_server.list_skills())
        self.assertIn("skills", result)
        self.assertIn("skill://pr", result["skills"])
        self.assertIn("skill://commit", result["skills"])
        self.assertIn("skill://review", result["skills"])
        self.assertIn("skill://filereview", result["skills"])
        self.assertIn("skill://issue", result["skills"])
        self.assertIn("skill://blame", result["skills"])
        self.assertIn("skill://release", result["skills"])
        self.assertIn("skill://fix", result["skills"])
        self.assertIn("linter", result)
        self.assertEqual(result["linter"], "linter://config")

    def test_skill_resources_exist(self):
        """Verify all resource handler functions are defined."""
        funcs = [
            mcp_server.get_skill_pr,
            mcp_server.get_skill_commit,
            mcp_server.get_skill_review,
            mcp_server.get_skill_filereview,
            mcp_server.get_skill_issue,
            mcp_server.get_skill_blame,
            mcp_server.get_skill_release,
            mcp_server.get_skill_fix,
            mcp_server.get_linter_config,
            mcp_server.get_baseline_summary,
        ]
        for fn in funcs:
            self.assertTrue(callable(fn), f"{fn} should be callable")


class TestSkillRegistryAgreement(unittest.TestCase):
    """The MCP server keeps its own copy of the skill list.

    It is not config.SKILL_FILES_BY_TYPE — unifying the two is a separate
    change — so this is what keeps them from drifting: a type added to one list
    and not the other would leave the resource list and the commands disagreeing
    about which skills exist.
    """

    def test_the_two_skill_registries_agree(self):
        from src.config import SKILL_FILES_BY_TYPE

        self.assertEqual(set(mcp_server.SKILL_FILES), set(SKILL_FILES_BY_TYPE))
        for skill_type, filename in SKILL_FILES_BY_TYPE.items():
            self.assertEqual(mcp_server.SKILL_FILES[skill_type], filename)


class TestReleaseResource(unittest.TestCase):
    """Tests for the skill://release resource handler."""

    def test_returns_file_content(self):
        """get_skill_release returns the .gitpr.release.md content."""
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, ".gitpr.release.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write("# Release persona")
            with patch("src.config.resolve_skill_path", return_value=path):
                self.assertEqual(mcp_server.get_skill_release(), "# Release persona")

    def test_missing_file_returns_not_found_json(self):
        """Missing .gitpr.release.md degrades to the shared not_found JSON."""
        with patch("src.config.resolve_skill_path", return_value="C:/nope/.gitpr.release.md"):
            result = json.loads(mcp_server.get_skill_release())
        self.assertEqual(result["status"], "not_found")


class TestResolveProvider(unittest.TestCase):
    """Tests for the _resolve_provider helper."""

    @patch("src.config.get_ai_provider")
    def test_returns_explicit_provider(self, mock_get):
        """Returns the explicitly requested provider."""
        result = mcp_server._resolve_provider("deepseek")
        self.assertEqual(result, "deepseek")
        mock_get.assert_not_called()

    @patch("src.config.get_ai_provider")
    def test_falls_back_to_default(self, mock_get):
        """Falls back to the .env default when no provider specified."""
        mock_get.return_value = "gemini"
        result = mcp_server._resolve_provider("")
        self.assertEqual(result, "gemini")

    @patch("src.config.get_ai_provider")
    def test_ultimate_fallback(self, mock_get):
        """Returns 'gemini' when everything fails."""
        mock_get.side_effect = Exception("no config")
        result = mcp_server._resolve_provider("")
        self.assertEqual(result, "gemini")


class TestToolsCatalog(unittest.TestCase):
    """Tests for the _build_tools_catalog and --list functionality."""

    def test_catalog_has_server_and_version(self):
        """Catalog includes server name and version."""
        catalog = mcp_server._build_tools_catalog()
        self.assertEqual(catalog["server"], "gitpr")
        self.assertIn("version", catalog)
        self.assertIsInstance(catalog["version"], str)

    def test_catalog_has_all_sections(self):
        """Catalog contains tools, resources, and prompts arrays."""
        catalog = mcp_server._build_tools_catalog()
        self.assertIn("tools", catalog)
        self.assertIn("resources", catalog)
        self.assertIn("prompts", catalog)
        self.assertIsInstance(catalog["tools"], list)
        self.assertIsInstance(catalog["resources"], list)
        self.assertIsInstance(catalog["prompts"], list)

    def test_catalog_tools_have_required_fields(self):
        """Every tool has name, description, parameters, and annotations."""
        catalog = mcp_server._build_tools_catalog()
        for tool in catalog["tools"]:
            self.assertIn("name", tool)
            self.assertIn("description", tool)
            self.assertIn("parameters", tool)
            self.assertIn("annotations", tool)
            # Verify it's not empty
            self.assertTrue(tool["name"], f"Tool has empty name")
            self.assertTrue(tool["description"], f"Tool '{tool['name']}' has empty description")

    def test_catalog_has_all_expected_tools(self):
        """Catalog includes all 18 registered tools."""
        catalog = mcp_server._build_tools_catalog()
        tool_names = {t["name"] for t in catalog["tools"]}
        expected = {
            "get_git_context",
            "analyze_diff",
            "list_unstaged_files",
            "analyze_unstaged_diff",
            "get_full_diff",
            "generate_commit_message",
            "review_code",
            "full_review",
            "generate_pr_description",
            "run_linter",
            "analyze_blame",
            "generate_issue",
            "list_fix_candidates",
            "review_remote_pr",
            "get_usage_metrics",
            "get_baseline_status",
            "run_check",
            "publish_pull_request",
        }
        missing = expected - tool_names
        extra = tool_names - expected
        self.assertEqual(tool_names, expected,
                         f"Missing: {missing}, Unexpected: {extra}")

    def test_catalog_resources_have_required_fields(self):
        """Every resource has uri, name, description, and mimeType."""
        catalog = mcp_server._build_tools_catalog()
        for resource in catalog["resources"]:
            self.assertIn("uri", resource)
            self.assertIn("name", resource)
            self.assertIn("description", resource)
            self.assertIn("mimeType", resource)

    def test_the_baseline_resource_is_catalogued(self):
        """The summary is a resource too, so an agent can watch it instead of calling."""
        catalog = mcp_server._build_tools_catalog()
        uris = {resource["uri"] for resource in catalog["resources"]}

        self.assertIn("baseline://summary", uris)

    def test_catalog_prompts_have_required_fields(self):
        """Every prompt has name and description."""
        catalog = mcp_server._build_tools_catalog()
        for prompt in catalog["prompts"]:
            self.assertIn("name", prompt)
            self.assertIn("description", prompt)

    def test_get_tools_catalog_json_returns_valid_json(self):
        """_get_tools_catalog_json returns parseable JSON."""
        json_str = mcp_server._get_tools_catalog_json()
        parsed = json.loads(json_str)
        self.assertEqual(parsed["server"], "gitpr")
        self.assertIn("tools", parsed)

    def test_tools_with_params_have_typed_parameters(self):
        """Tools that accept parameters have proper type annotations."""
        catalog = mcp_server._build_tools_catalog()
        for tool in catalog["tools"]:
            for param_name, param_info in tool["parameters"].items():
                self.assertIn("type", param_info,
                              f"Parameter '{param_name}' in '{tool['name']}' missing type")
                self.assertIn("required", param_info,
                              f"Parameter '{param_name}' in '{tool['name']}' missing required flag")
                self.assertIn("description", param_info,
                              f"Parameter '{param_name}' in '{tool['name']}' missing description")

    def test_analyze_blame_has_required_params(self):
        """analyze_blame correctly marks file_path, start_line, end_line as required."""
        catalog = mcp_server._build_tools_catalog()
        blame = next(t for t in catalog["tools"] if t["name"] == "analyze_blame")
        self.assertTrue(blame["parameters"]["file_path"]["required"])
        self.assertTrue(blame["parameters"]["start_line"]["required"])
        self.assertTrue(blame["parameters"]["end_line"]["required"])

    def test_run_list_prints_to_stdout(self):
        """_run_list prints the catalog JSON to the real stdout."""
        # _run_list writes to sys.__stdout__ (the real OS stdout) to bypass
        # the _MCPStdout guard.  Patch sys.__stdout__ to capture the output.
        with patch("sys.__stdout__", new_callable=io.StringIO) as mock_stdout:
            mcp_server._run_list()
            output = mock_stdout.getvalue()
            parsed = json.loads(output)
            self.assertEqual(parsed["server"], "gitpr")
            self.assertIn("tools", parsed)


class TestInstallConfigDescriptions(unittest.TestCase):
    """Tests that --install config entries include description and _tools metadata."""

    def test_all_editor_templates_have_description(self):
        """Every editor config template includes a description field."""
        from src.mcp_server import _CONFIG_TEMPLATES
        for editor, config in _CONFIG_TEMPLATES.items():
            entry = config.get("entry", {}).get("gitpr", {})
            if editor == "zed":
                # Zed nests config under "command" key
                entry = entry.get("command", {})
            self.assertIn("description", entry,
                          f"Editor '{editor}' is missing 'description' in its config entry")
            self.assertTrue(entry["description"],
                            f"Editor '{editor}' has empty description")

    def test_claude_code_description_includes_list_hint(self):
        """The claude-code config description mentions gitpr-mcp --list."""
        from src.mcp_server import _CONFIG_TEMPLATES
        desc = _CONFIG_TEMPLATES["claude-code"]["entry"]["gitpr"]["description"]
        self.assertIn("gitpr-mcp --list", desc)

    def test_get_compact_tools_returns_list_of_dicts(self):
        """_get_compact_tools returns a list of {name, description} dicts."""
        tools = mcp_server._get_compact_tools()
        self.assertIsInstance(tools, list)
        self.assertGreater(len(tools), 0)
        for tool in tools:
            self.assertIn("name", tool)
            self.assertIn("description", tool)
            self.assertIsInstance(tool["name"], str)
            self.assertIsInstance(tool["description"], str)

    def test_get_compact_tools_matches_catalog(self):
        """_get_compact_tools has the same count as the full catalog tools."""
        compact = mcp_server._get_compact_tools()
        catalog = mcp_server._build_tools_catalog()
        self.assertEqual(len(compact), len(catalog["tools"]))

    def test_get_compact_tools_names_match_catalog(self):
        """_get_compact_tools names match the full catalog exactly."""
        compact = mcp_server._get_compact_tools()
        catalog = mcp_server._build_tools_catalog()
        compact_names = {t["name"] for t in compact}
        catalog_names = {t["name"] for t in catalog["tools"]}
        self.assertEqual(compact_names, catalog_names)

    def test_install_for_unknown_editor_lists_all_valid_options(self):
        """Unknown editor error includes claude-code and all CLI --install choices."""
        ok, msg = mcp_server._install_for_editor("unknown-editor", Path("."))
        self.assertFalse(ok)
        for option in ("vscode", "cursor", "claude-code", "claude", "zed", "auto"):
            self.assertIn(option, msg)


class TestWriteRealStdout(unittest.TestCase):
    """Tests for the _write_real_stdout helper."""

    def test_writes_to_real_stdout(self):
        """_write_real_stdout writes to sys.__stdout__ when available."""
        with patch("sys.__stdout__", new_callable=io.StringIO) as mock_stdout:
            mcp_server._write_real_stdout("test output")
            self.assertEqual(mock_stdout.getvalue(), "test output")

    def test_falls_back_to_original_stdout(self):
        """_write_real_stdout falls back to _original_stdout if __stdout__ is absent."""
        saved = getattr(sys, '__stdout__', None)
        try:
            if hasattr(sys, '__stdout__'):
                delattr(sys, '__stdout__')
            original_stdout = io.StringIO()
            with patch.object(mcp_server, "_original_stdout", original_stdout):
                mcp_server._write_real_stdout("fallback")
                self.assertEqual(original_stdout.getvalue(), "fallback")
        finally:
            if saved is not None:
                sys.__stdout__ = saved


class TestToolRegistry(unittest.TestCase):
    """Tests for _get_tool_registry and _TOOL_FUNCS."""

    def test_registry_has_all_18_tools(self):
        """_get_tool_registry returns all 18 tools."""
        registry = mcp_server._get_tool_registry()
        self.assertEqual(len(registry), 18)

    def test_every_tool_has_func(self):
        """Every tool in the registry has a callable 'func'."""
        registry = mcp_server._get_tool_registry()
        for name, entry in registry.items():
            self.assertIsNotNone(entry["func"],
                                 f"Tool '{name}' has no callable in _TOOL_FUNCS")
            self.assertTrue(callable(entry["func"]),
                            f"Tool '{name}' func is not callable")

    def test_registry_matches_catalog_names(self):
        """Registry names exactly match the catalog tool names."""
        registry = mcp_server._get_tool_registry()
        catalog = mcp_server._build_tools_catalog()
        self.assertEqual(set(registry.keys()),
                         {t["name"] for t in catalog["tools"]})

    def test_analyze_blame_params_required(self):
        """analyze_blame has file_path, start_line, end_line marked required."""
        registry = mcp_server._get_tool_registry()
        blame = registry["analyze_blame"]
        self.assertTrue(blame["parameters"]["file_path"]["required"])
        self.assertTrue(blame["parameters"]["start_line"]["required"])
        self.assertTrue(blame["parameters"]["end_line"]["required"])


class TestPrettifyResult(unittest.TestCase):
    """Tests for _prettify_result."""

    def test_pretty_prints_valid_json(self):
        """Valid JSON is re-dumped with indentation."""
        result = mcp_server._prettify_result('{"a":1,"b":"x"}')
        self.assertIn('\n', result)
        parsed = json.loads(result)
        self.assertEqual(parsed, {"a": 1, "b": "x"})

    def test_returns_raw_for_non_json(self):
        """Non-JSON strings are returned unchanged."""
        raw = "this is not json at all"
        result = mcp_server._prettify_result(raw)
        self.assertEqual(result, raw)

    def test_handles_empty_string(self):
        """Empty string returns as-is."""
        self.assertEqual(mcp_server._prettify_result(""), "")


class TestRunTool(unittest.TestCase):
    """Tests for the _run_tool function (direct CLI tool invocation)."""

    def setUp(self):
        # Ensure we start unpatched after each test
        mcp_server._unpatch_output()

    def tearDown(self):
        mcp_server._unpatch_output()

    @patch("src.core.get_repo_name")
    @patch("src.core.get_current_branch")
    def test_get_git_context_success(self, mock_branch, mock_repo):
        """_run_tool get_git_context returns 0 and prints valid JSON."""
        mock_branch.return_value = "feature/x"
        mock_repo.return_value = "org/repo"
        with patch("sys.__stdout__", new_callable=io.StringIO) as mock_stdout:
            exit_code = mcp_server._run_tool("get_git_context")
            self.assertEqual(exit_code, 0)
            output = mock_stdout.getvalue()
            parsed = json.loads(output)
            self.assertEqual(parsed["branch"], "feature/x")
            self.assertEqual(parsed["repository"], "org/repo")

    def test_help_mode_prints_all_tools(self):
        """_run_tool with empty name prints help listing and returns 0."""
        with patch("sys.__stdout__", new_callable=io.StringIO) as mock_stdout:
            exit_code = mcp_server._run_tool("")
            self.assertEqual(exit_code, 0)
            output = mock_stdout.getvalue()
            # Should mention all 12 tools
            for tool_name in _get_expected_tool_names():
                self.assertIn(tool_name, output,
                              f"Help output missing tool: {tool_name}")

    def test_unknown_tool_returns_error(self):
        """_run_tool with unknown name returns 1 and JSON error."""
        with patch("sys.__stdout__", new_callable=io.StringIO) as mock_stdout:
            exit_code = mcp_server._run_tool("nonexistent_tool")
            self.assertEqual(exit_code, 1)
            output = mock_stdout.getvalue()
            self.assertIn('"status": "error"', output)
            self.assertIn("nonexistent_tool", output)
            # Followed by help listing
            self.assertIn("Available tools", output)

    def test_invalid_tool_args_json(self):
        """_run_tool with invalid --tool-args returns 1 and error."""
        with patch("sys.__stdout__", new_callable=io.StringIO) as mock_stdout:
            exit_code = mcp_server._run_tool("get_git_context", "not valid json")
            self.assertEqual(exit_code, 1)
            output = mock_stdout.getvalue()
            self.assertIn('"status": "error"', output)
            self.assertIn("Invalid --tool-args JSON", output)

    def test_tool_args_not_a_dict(self):
        """_run_tool with array as --tool-args returns 1 and error."""
        with patch("sys.__stdout__", new_callable=io.StringIO) as mock_stdout:
            exit_code = mcp_server._run_tool("get_git_context", "[1, 2, 3]")
            self.assertEqual(exit_code, 1)
            output = mock_stdout.getvalue()
            self.assertIn("must be a JSON object", output)

    def test_missing_required_args(self):
        """_run_tool analyze_blame without required args returns 1."""
        with patch("sys.__stdout__", new_callable=io.StringIO) as mock_stdout:
            exit_code = mcp_server._run_tool("analyze_blame")
            self.assertEqual(exit_code, 1)
            output = mock_stdout.getvalue()
            self.assertIn("Missing required argument", output)

    @patch("src.blame_engine.run_blame_analysis")
    def test_analyze_blame_with_valid_args(self, mock_blame):
        """_run_tool analyze_blame with valid args returns 0 and result."""
        mock_blame.return_value = [{"hash": "abc123", "status": "ORIGIN"}]
        args_json = '{"file_path": "src/main.py", "start_line": "10", "end_line": "20"}'
        with patch("sys.__stdout__", new_callable=io.StringIO) as mock_stdout:
            exit_code = mcp_server._run_tool("analyze_blame", args_json)
            self.assertEqual(exit_code, 0)
            output = mock_stdout.getvalue()
            parsed = json.loads(output)
            self.assertEqual(parsed["status"], "success")
            self.assertEqual(len(parsed["entries"]), 1)

    @patch("src.core.generate_pr_content")
    @patch("src.core.get_git_diff")
    def test_generate_commit_message_passes_provider(self, mock_diff, mock_gen):
        """_run_tool generate_commit_message forwards provider param."""
        mock_diff.return_value = "diff content"
        mock_gen.return_value = {"commit_message": "feat: test"}
        args_json = '{"provider": "gemini"}'
        with patch("sys.__stdout__", new_callable=io.StringIO) as mock_stdout:
            exit_code = mcp_server._run_tool("generate_commit_message", args_json)
            self.assertEqual(exit_code, 0)
            output = mock_stdout.getvalue()
            parsed = json.loads(output)
            self.assertIn("commit_message", parsed)
            # Verify provider was passed through (positional after diff_text)
            mock_gen.assert_called_once_with("commit", "commit", "diff content", "gemini")

    @patch("src.core.generate_pr_content")
    def test_tool_handles_system_exit_gracefully(self, mock_gen):
        """_run_tool: when the tool itself catches an error, output includes error status."""
        mock_gen.side_effect = SystemExit(0)
        with patch("sys.__stdout__", new_callable=io.StringIO) as mock_stdout:
            exit_code = mcp_server._run_tool("generate_commit_message",
                                              '{"diff_text": "test diff"}')
            # The tool catches SystemExit internally and returns a JSON error
            output = mock_stdout.getvalue()
            parsed = json.loads(output)
            # The result reflects the internal error handling of the tool
            self.assertIn(parsed.get("status", ""), ["error", "success"])


class TestDescribeTool(unittest.TestCase):
    """Tests for gitpr-mcp --describe <tool>."""

    def _describe(self, tool_name):
        with patch("sys.__stdout__", new_callable=io.StringIO) as mock_stdout:
            exit_code = mcp_server._run_describe(tool_name)
        return exit_code, mock_stdout.getvalue()

    def test_describe_tool_with_defaults(self):
        """--describe returns the catalog entry plus the derived default/enum."""
        exit_code, output = self._describe("generate_issue")
        self.assertEqual(exit_code, 0)
        payload = json.loads(output)
        self.assertEqual(payload["name"], "generate_issue")
        self.assertTrue(payload["description"])
        self.assertIsInstance(payload["annotations"], dict)
        param = payload["parameters"]["context_type"]
        self.assertEqual(param["type"], "string")
        self.assertFalse(param["required"])
        self.assertEqual(param["default"], "diff")
        self.assertEqual(param["enum"], ["diff", "history", "blame"])
        self.assertTrue(param["description"])

    def test_describe_example_fills_defaults(self):
        """The example is a ready-to-run --tool line with defaults filled in."""
        _, output = self._describe("generate_issue")
        payload = json.loads(output)
        self.assertEqual(
            payload["example"],
            'gitpr-mcp --tool generate_issue --tool-args \'{"context_type": "diff"}\'',
        )

    def test_describe_required_params_get_placeholders(self):
        """Required string params become '...' in the example, without a default."""
        exit_code, output = self._describe("analyze_blame")
        self.assertEqual(exit_code, 0)
        payload = json.loads(output)
        for name in ("file_path", "start_line", "end_line"):
            self.assertTrue(payload["parameters"][name]["required"])
            self.assertNotIn("default", payload["parameters"][name])
        self.assertEqual(
            payload["example"],
            "gitpr-mcp --tool analyze_blame --tool-args "
            '\'{"file_path": "...", "start_line": "...", "end_line": "..."}\'',
        )

    def test_describe_boolean_defaults_in_example(self):
        """Boolean defaults appear verbatim in the example."""
        _, output = self._describe("publish_pull_request")
        payload = json.loads(output)
        self.assertEqual(payload["parameters"]["draft"]["type"], "boolean")
        self.assertFalse(payload["parameters"]["draft"]["default"])
        self.assertIn('"title": "..."', payload["example"])
        self.assertIn('"draft": false', payload["example"])

    def test_describe_tool_without_params(self):
        """A tool without parameters keeps the short example, no --tool-args."""
        exit_code, output = self._describe("get_full_diff")
        self.assertEqual(exit_code, 0)
        payload = json.loads(output)
        self.assertEqual(payload["parameters"], {})
        self.assertEqual(payload["example"], "gitpr-mcp --tool get_full_diff")

    def test_describe_unknown_tool_returns_json_error_only(self):
        """Unknown tool prints a JSON error with available_tools and exit 1."""
        exit_code, output = self._describe("no_such_tool")
        self.assertEqual(exit_code, 1)
        payload = json.loads(output)
        self.assertEqual(payload["status"], "error")
        self.assertIn("no_such_tool", payload["message"])
        self.assertIn("generate_issue", payload["available_tools"])

    def test_provider_and_fail_on_have_enums(self):
        """Closed-set params carry the hand-written enum in the catalog."""
        _, provider_output = self._describe("generate_commit_message")
        provider = json.loads(provider_output)["parameters"]["provider"]
        self.assertIn("gemini", provider["enum"])
        _, check_output = self._describe("run_check")
        fail_on = json.loads(check_output)["parameters"]["fail_on"]
        self.assertEqual(fail_on["enum"], ["", "info", "warning", "error"])

    def test_list_catalog_includes_defaults_and_enums(self):
        """--list uses the same enriched parameters as --describe."""
        catalog = json.loads(mcp_server._get_tools_catalog_json())
        issue = next(t for t in catalog["tools"] if t["name"] == "generate_issue")
        self.assertEqual(issue["parameters"]["context_type"]["default"], "diff")
        self.assertIn("enum", issue["parameters"]["context_type"])
        self.assertNotIn("example", issue)

    def test_catalog_only_param_is_dropped(self):
        """Signature is the truth: a param only in the catalog is discarded."""
        def handler(keep: str = "x") -> str:
            return keep

        tool = {
            "name": "fake_tool",
            "parameters": {
                "keep": {"type": "string", "required": True, "description": "kept"},
                "stale": {"type": "string", "required": False, "description": "stale"},
            },
        }
        with patch.dict(mcp_server._TOOL_FUNCS, {"fake_tool": handler}):
            mcp_server._merge_signature_parameters(tool)
        self.assertEqual(list(tool["parameters"]), ["keep"])
        kept = tool["parameters"]["keep"]
        self.assertFalse(kept["required"])
        self.assertEqual(kept["default"], "x")
        self.assertEqual(kept["description"], "kept")

    def test_signature_only_param_is_included(self):
        """A param only in the signature is included with an empty description."""
        def handler(required_one: str, flag: bool = False) -> str:
            return required_one or flag

        tool = {"name": "fake_tool", "parameters": {}}
        with patch.dict(mcp_server._TOOL_FUNCS, {"fake_tool": handler}):
            mcp_server._merge_signature_parameters(tool)
        self.assertEqual(list(tool["parameters"]), ["required_one", "flag"])
        self.assertTrue(tool["parameters"]["required_one"]["required"])
        self.assertEqual(tool["parameters"]["required_one"]["description"], "")
        self.assertNotIn("default", tool["parameters"]["required_one"])
        self.assertEqual(tool["parameters"]["flag"]["type"], "boolean")
        self.assertFalse(tool["parameters"]["flag"]["default"])

    def test_catalog_parameters_match_handler_signatures(self):
        """Drift guard: the enriched catalog cannot disagree with the handlers."""
        import inspect

        catalog = mcp_server._build_tools_catalog()
        for tool in catalog["tools"]:
            func = mcp_server._TOOL_FUNCS[tool["name"]]
            signature = inspect.signature(func)
            self.assertEqual(
                list(tool["parameters"]),
                list(signature.parameters),
                f"Parameter mismatch in '{tool['name']}'",
            )
            for name, param in signature.parameters.items():
                meta = tool["parameters"][name]
                has_default = param.default is not inspect.Parameter.empty
                self.assertEqual(
                    meta["required"], not has_default,
                    f"required mismatch for '{tool['name']}.{name}'",
                )
                if has_default:
                    self.assertEqual(
                        meta["default"], param.default,
                        f"default mismatch for '{tool['name']}.{name}'",
                    )
                else:
                    self.assertNotIn("default", meta)


class TestMainCli(unittest.TestCase):
    """Integration-style tests that call main() with simulated argv."""

    def test_main_tool_get_git_context(self):
        """main() with --tool get_git_context does NOT start the server."""
        with patch.object(sys, "argv", ["gitpr-mcp", "--tool", "get_git_context"]):
            with patch("src.core.get_current_branch", return_value="main"):
                with patch("src.core.get_repo_name", return_value="test/repo"):
                    with patch("sys.__stdout__", new_callable=io.StringIO) as mock_out:
                        with patch.object(mcp_server.mcp, "run") as mock_run:
                            try:
                                mcp_server.main()
                            except SystemExit:
                                pass
                            mock_run.assert_not_called()
                            output = mock_out.getvalue()
                            self.assertIn("test/repo", output)

    def test_main_tool_listing(self):
        """main() with bare --tool prints help and does NOT start the server."""
        with patch.object(sys, "argv", ["gitpr-mcp", "--tool"]):
            with patch("sys.__stdout__", new_callable=io.StringIO) as mock_out:
                with patch.object(mcp_server.mcp, "run") as mock_run:
                    try:
                        mcp_server.main()
                    except SystemExit:
                        pass
                    mock_run.assert_not_called()
                    output = mock_out.getvalue()
                    self.assertIn("Available tools", output)

    def test_main_mutually_exclusive_list_and_tool(self):
        """argparse exits with error when --list and --tool are combined."""
        with patch.object(sys, "argv", ["gitpr-mcp", "--list", "--tool"]):
            with self.assertRaises(SystemExit):
                mcp_server.main()

    def test_main_describe(self):
        """main() with --describe <tool> prints the payload and does NOT start the server."""
        with patch.object(sys, "argv", ["gitpr-mcp", "--describe", "generate_issue"]):
            with patch("sys.__stdout__", new_callable=io.StringIO) as mock_out:
                with patch.object(mcp_server.mcp, "run") as mock_run:
                    with self.assertRaises(SystemExit) as ctx:
                        mcp_server.main()
                    self.assertEqual(ctx.exception.code, 0)
                    mock_run.assert_not_called()
                    payload = json.loads(mock_out.getvalue())
                    self.assertEqual(payload["name"], "generate_issue")
                    self.assertIn("--tool-args", payload["example"])

    def test_main_mutually_exclusive_describe_and_tool(self):
        """argparse exits with error when --describe and --tool are combined."""
        with patch.object(sys, "argv", ["gitpr-mcp", "--describe", "x", "--tool"]):
            with self.assertRaises(SystemExit) as ctx:
                mcp_server.main()
            self.assertNotEqual(ctx.exception.code, 0)


class TestOffloadDecorator(unittest.TestCase):
    """Tests for the _offload decorator that moves handlers off the event loop."""

    def test_wrapped_handler_runs_on_worker_thread(self):
        """_offload-wrapped functions execute on a different thread."""
        caller_thread = threading.get_ident()
        observed = {}

        def handler():
            observed["thread"] = threading.get_ident()
            return "done"

        result = asyncio.run(mcp_server._offload(handler)())
        self.assertEqual(result, "done")
        self.assertNotEqual(observed["thread"], caller_thread)

    def test_wrapped_handler_returns_value(self):
        """The wrapper returns the sync function's return value."""
        async def run():
            return await mcp_server._offload(lambda: {"ok": True})()

        self.assertEqual(asyncio.run(run()), {"ok": True})

    def test_wrapped_handler_propagates_exceptions(self):
        """Exceptions from the sync function propagate through the wrapper."""
        def boom():
            raise ValueError("nope")

        with self.assertRaises(ValueError):
            asyncio.run(mcp_server._offload(boom)())

    def test_wrapped_preserves_name_signature_and_wrapped(self):
        """functools.wraps keeps name/signature/__wrapped__ for FastMCP."""
        self.assertTrue(inspect.iscoroutinefunction(mcp_server.run_linter))
        params = inspect.signature(mcp_server.generate_commit_message).parameters
        self.assertIn("provider", params)
        self.assertIn("diff_text", params)
        self.assertTrue(callable(mcp_server.run_linter.__wrapped__))
        self.assertFalse(
            inspect.iscoroutinefunction(mcp_server.run_linter.__wrapped__)
        )

    def test_all_registered_tools_are_async_in_fastmcp(self):
        """Every tool FastMCP registered must be async (offloaded)."""
        for name in _get_expected_tool_names():
            tool = mcp_server.mcp._tool_manager.get_tool(name)
            self.assertTrue(
                tool.is_async, f"Tool '{name}' is not async in FastMCP"
            )

    def test_tool_funcs_stay_sync_for_cli_mode(self):
        """_TOOL_FUNCS values are the original sync functions (--tool mode)."""
        for name, func in mcp_server._TOOL_FUNCS.items():
            self.assertFalse(
                inspect.iscoroutinefunction(func),
                f"_TOOL_FUNCS['{name}'] must stay sync for --tool CLI mode",
            )

    def test_concurrent_calls_do_not_block_the_loop(self):
        """A slow offloaded call does not block other loop work."""
        import time

        async def scenario():
            slow = mcp_server._offload(lambda: time.sleep(0.3))()
            fast = mcp_server._offload(lambda: "fast")()
            slow_task = asyncio.create_task(slow)
            await asyncio.sleep(0.05)  # let the slow one start on its worker
            fast_result = await asyncio.wait_for(fast, timeout=1.0)
            self.assertEqual(fast_result, "fast")
            await slow_task

        asyncio.run(scenario())


def _get_expected_tool_names():
    """Return the set of all 18 tool names expected in the registry."""
    return {
        "get_git_context",
        "analyze_diff",
        "list_unstaged_files",
        "analyze_unstaged_diff",
        "get_full_diff",
        "generate_commit_message",
        "review_code",
        "full_review",
        "generate_pr_description",
        "run_linter",
        "analyze_blame",
        "generate_issue",
        "list_fix_candidates",
        "review_remote_pr",
        "get_usage_metrics",
        "get_baseline_status",
        "run_check",
        "publish_pull_request",
    }


class TestEditorExtensionMcpTools(unittest.TestCase):
    """Tests for the MCP tools and parameters used by the Editor Extension."""

    @patch("src.metrics.log_local_metric")
    @patch("src.application.use_cases.run_check.execute_check")
    def test_run_check_returns_json_envelope_and_logs_metric(
        self, mock_exec, mock_metric
    ):
        """run_check returns the structured JSON envelope and records mcp:check."""
        from src.domain.check.check_types import (
            CheckFinding,
            CheckOutputFormat,
            CheckResult,
            CheckSeverity,
            CheckSummary,
        )

        mock_exec.return_value = CheckResult(
            findings=[
                CheckFinding(
                    fingerprint="fp-1",
                    rule_id="no-console",
                    category="style",
                    file_path="src/app.py",
                    line_start=12,
                    line_end=12,
                    severity=CheckSeverity.WARNING,
                    source="linter",
                    message="Found token ghp_1234567890abcdefghijklmnopqrstuvwxyz in log",
                    suggestion="Remove secret",
                    baseline_status="new",
                )
            ],
            exit_code=0,
            fail_on=CheckSeverity.ERROR,
            output_format=CheckOutputFormat.JSON,
            output_path=None,
            summary=CheckSummary(total=1, countable=1, warnings=1, new=1),
            analysis_version="0.0.37",
        )

        raw = _call_tool(mcp_server.run_check, fail_on="error", base="origin/main", no_ia=True)
        payload = json.loads(raw)
        self.assertEqual(payload["status"], "success")
        self.assertEqual(payload["exit_code"], 0)
        self.assertEqual(len(payload["findings"]), 1)
        self.assertEqual(payload["findings"][0]["file_path"], "src/app.py")
        self.assertEqual(payload["findings"][0]["line_start"], 12)
        self.assertNotIn("ghp_1234567890abcdefghijklmnopqrstuvwxyz", payload["findings"][0]["message"])
        mock_metric.assert_called_once()
        self.assertEqual(mock_metric.call_args.kwargs["command"], "mcp:check")

    @patch("src.metrics.log_local_metric")
    @patch("src.mcp_server._resolve_scm_target")
    @patch("src.core.get_current_branch", return_value="feat/ext")
    @patch("src.core.get_base_branch", return_value="main")
    @patch("src.core.get_git_full_diff", return_value="")
    @patch("src.project_config.verify_remote_base")
    def test_publish_pull_request_needs_push(
        self, _verify, _mock_diff, _mock_base, _mock_head, mock_scm, mock_metric
    ):
        """publish_pull_request returns needs_push when branch is not on origin."""
        import src.application.use_cases.publish_pull_request  # noqa: F401

        provider = MagicMock()
        provider.name = "github"
        provider.token = "tok"
        provider.check_existing_pull_request.return_value = None
        repo_ref = MagicMock()
        mock_scm.return_value = (provider, repo_ref, "")

        with patch(
            "src.application.use_cases.publish_pull_request._branch_needs_push",
            return_value=True,
        ):
            raw = _call_tool(
                mcp_server.publish_pull_request,
                title="feat: add extension",
                body="## Summary\nDetails",
                base="main",
                draft=False,
            )

        payload = json.loads(raw)
        self.assertEqual(payload["status"], "needs_push")
        provider.create_pull_request.assert_not_called()
        mock_metric.assert_called_once()
        self.assertEqual(mock_metric.call_args.kwargs["command"], "mcp:publish_pr")

    @patch("src.metrics.log_local_metric")
    @patch("src.mcp_server._resolve_scm_target")
    @patch("src.core.get_current_branch", return_value="feat/ext")
    @patch("src.core.get_base_branch", return_value="main")
    @patch("src.core.get_git_full_diff", return_value="")
    @patch("src.project_config.verify_remote_base")
    def test_publish_pull_request_masks_secrets_on_error(
        self, _verify, _mock_diff, _mock_base, _mock_head, mock_scm, _mock_metric
    ):
        """publish_pull_request masks tokens in forge error messages."""
        import src.application.use_cases.publish_pull_request  # noqa: F401
        from src.infrastructure.scm import ScmProviderError

        provider = MagicMock()
        provider.name = "github"
        provider.token = "tok"
        provider.check_existing_pull_request.return_value = None
        provider.create_pull_request.side_effect = ScmProviderError(
            "github", 500, "Failed with token ghp_1234567890abcdefghijklmnopqrstuvwxyz"
        )
        repo_ref = MagicMock()
        mock_scm.return_value = (provider, repo_ref, "")

        with patch(
            "src.application.use_cases.publish_pull_request._branch_needs_push",
            return_value=False,
        ):
            raw = _call_tool(
                mcp_server.publish_pull_request,
                title="feat: add extension",
                body="## Summary\nDetails",
            )

        payload = json.loads(raw)
        self.assertEqual(payload["status"], "error")
        self.assertNotIn("ghp_1234567890abcdefghijklmnopqrstuvwxyz", payload["message"])

    @patch("src.metrics.log_local_metric")
    @patch("src.mcp_server._resolve_scm_target")
    @patch("src.core.get_current_branch", return_value="feat/ext")
    @patch("src.core.get_git_full_diff", return_value="")
    @patch("src.project_config.resolve_pull_request_base")
    def test_publish_pull_request_targets_the_project_base_branch(
        self, mock_resolve, _mock_diff, _mock_head, mock_scm, _mock_metric
    ):
        """The MCP tool resolves the target through the shared resolver, so a
        project that targets develop gets a develop pull request."""
        import src.application.use_cases.publish_pull_request  # noqa: F401
        from src.project_config import ResolvedBase

        mock_resolve.return_value = ResolvedBase(branch="develop", source="project")
        provider = MagicMock()
        provider.name = "github"
        provider.token = "tok"
        provider.check_existing_pull_request.return_value = None
        provider.create_pull_request.return_value = MagicMock(
            url="https://forge/pr/7", number=7
        )
        mock_scm.return_value = (provider, MagicMock(), "")

        with patch(
            "src.application.use_cases.publish_pull_request._branch_needs_push",
            return_value=False,
        ):
            raw = _call_tool(
                mcp_server.publish_pull_request, title="feat: x", body="body"
            )

        payload = json.loads(raw)
        self.assertEqual(payload["status"], "success")
        self.assertEqual(payload["target_branch"], "develop")
        request = provider.create_pull_request.call_args.args[1]
        self.assertEqual(request.target_branch, "develop")
        mock_resolve.assert_called_once_with("")

    @patch("src.metrics.log_local_metric")
    @patch("src.mcp_server._resolve_scm_target")
    @patch("src.core.get_current_branch", return_value="feat/ext")
    @patch("src.project_config.resolve_pull_request_base")
    def test_publish_pull_request_reports_a_missing_base_branch(
        self, mock_resolve, _mock_head, mock_scm, _mock_metric
    ):
        """A target that does not exist on origin is an error envelope, never
        a forge call with a branch that would fail there."""
        from src.project_config import BaseBranchError

        mock_resolve.side_effect = BaseBranchError(
            "The base branch 'next' does not exist on origin."
        )
        provider = MagicMock()
        provider.name = "github"
        mock_scm.return_value = (provider, MagicMock(), "")

        raw = _call_tool(
            mcp_server.publish_pull_request, title="feat: x", body="body"
        )

        payload = json.loads(raw)
        self.assertEqual(payload["status"], "error")
        self.assertIn("does not exist on origin", payload["message"])
        provider.create_pull_request.assert_not_called()

    @patch("src.application.use_cases.generate_mentor_explanation.explain_review")
    @patch("src.core.generate_pr_content")
    @patch("src.core.get_git_diff")
    def test_review_code_mentor_parameter_only(self, mock_diff, mock_gen, mock_mentor):
        """review_code appends mentor section only when mentor=True is passed."""
        mock_diff.return_value = "+x = 1"
        mock_gen.return_value = {"review": "Base review"}
        mentor_run = MagicMock()
        mentor_run.markdown = "## Junior Mentor\nExplanation"
        mock_mentor.return_value = mentor_run

        res_default = json.loads(_call_tool(mcp_server.review_code))
        self.assertEqual(res_default["review"], "Base review")
        mock_mentor.assert_not_called()

        res_mentor = json.loads(_call_tool(mcp_server.review_code, mentor=True))
        self.assertIn("## Junior Mentor", res_mentor["review"])
        mock_mentor.assert_called_once()

    @patch("src.application.use_cases.generate_pr_explanation.generate_pr_explanation")
    @patch("src.core.generate_pr_content")
    @patch("src.core.get_git_full_diff")
    def test_generate_pr_description_explain_parameter_only(
        self, mock_diff, mock_gen, mock_explain
    ):
        """generate_pr_description appends Reviewer Guide only when explain=True."""
        mock_diff.return_value = "+x = 1"
        mock_gen.return_value = {
            "commit_message": "feat: x",
            "pr_description": "PR body",
        }
        exp_obj = MagicMock()
        exp_obj.markdown = "## Reviewer Guide\nWalkthrough"
        mock_explain.return_value = exp_obj

        res_default = json.loads(_call_tool(mcp_server.generate_pr_description))
        self.assertEqual(res_default["pr_description"], "PR body")
        mock_explain.assert_not_called()

        res_explain = json.loads(
            _call_tool(mcp_server.generate_pr_description, explain=True)
        )
        self.assertIn("## Reviewer Guide", res_explain["pr_description"])
        mock_explain.assert_called_once()


if __name__ == "__main__":
    unittest.main()
