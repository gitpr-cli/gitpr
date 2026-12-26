from datetime import datetime
import time
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, TextArea, Label, Switch
from textual.containers import Vertical
from textual.binding import Binding

from src.core import get_current_branch, get_doc_url, resolve_output_path
from src.project_config import (
    resolve_issue_subissue_enabled,
    resolve_issue_transfer_enabled,
)
from src.infrastructure.scm import (
    IssueRequest,
    RepoRef,
    ScmNotSupportedError,
    ScmProviderError,
    TransferTargetRepo,
    provider_display_name,
    provider_is_github,
    parse_issue_url,
    resolve_scm_provider,
)
from src.issue_autoclose.issue_registry import GITIGNORE_ENTRY
from src.issue_autoclose.register_created_issue import register_created_issue
from src.ui.help_screen import HelpScreen
from src.ui.transfer_issue_screen import TransferIssueScreen
from src.i18n import __


class IssueApp(App):
    """Terminal Interface for editing and submitting Issues."""

    TITLE = __("GitPR - Issue Generator")
    ENABLE_COMMAND_PALETTE = False

    CSS = """
    Input { margin-bottom: 1; }
    TextArea { height: 1fr; }
    Label { margin-top: 1; text-style: bold; color: $accent; }
    """

    BINDINGS = [
        Binding("f1", "show_help", __("Help")),
        Binding("f2", "save_local", __("Save Local")),
        Binding("f3", "create_issue", __("Create Issue")),
        Binding("escape", "quit", __("Exit")),
    ]

    def __init__(
        self,
        issue_data,
        repo_info,
        github_token,
        provider=None,
        repo_ref=None,
        record_in_registry: bool = True,
        learn_more_doc: str | None = None,
        parent_issue: int | str | None = None,
        remove_from_projects: bool = False,
        project_cleanup_delay: float = 2.5,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.issue_data = issue_data
        self.repo_info = repo_info
        self.github_token = github_token
        self.record_in_registry = record_in_registry
        self.learn_more_doc = learn_more_doc
        self._parent_prefill = (
            str(parent_issue) if parent_issue not in (None, "") else ""
        )
        parsed_parent, parsed_parent_repo = self._parse_parent_value(parent_issue)
        self.parent_issue = parsed_parent
        self.remove_from_projects = bool(remove_from_projects)
        self.project_cleanup_delay = max(0.0, float(project_cleanup_delay))
        # Multi-forge SCM client (same fallback contract as PrPublishApp).
        if provider is None:
            provider = resolve_scm_provider({"token": github_token or ""})
        if repo_ref is None:
            if "/" in (repo_info or ""):
                workspace, _, name = repo_info.partition("/")
            else:
                workspace, name = "", repo_info or ""
            repo_ref = RepoRef(
                raw=repo_info or "",
                workspace=workspace,
                name=name,
                provider="github",
            )
        self.provider = provider
        self.repo_ref = repo_ref
        self._initial_parent_repo = self._normalize_parent_repo(parsed_parent_repo)
        self.final_action = None
        self.final_message = ""
        self.needs_new_token = False
        self._pending_issue_result = None
        self._pending_issue_title = ""
        self._pending_parent_issue = self.parent_issue
        self._pending_parent_repo = self._initial_parent_repo
        self._subissue_switch_enabled = resolve_issue_subissue_enabled()
        self._subissue_parent_invalid = False

        branch = get_current_branch()
        self.branch = branch
        repo_display = self.repo_info if self.repo_info else __("Local Repository")
        self.sub_title = __("{repo} | Branch: {branch}", repo=repo_display, branch=branch)

    def compose(self) -> ComposeResult:
        """Builds the interface layout."""
        yield Header(show_clock=True)
        with Vertical():
            yield Label(__("📌 Issue Title"))
            yield Input(value=self.issue_data.get("titulo", ""), id="issue_title")

            show_switch = self._subissue_switch_enabled
            show_parent = show_switch or self.parent_issue is not None
            if show_switch:
                yield Label(__("🔗 Create as Sub-issue?"))
                yield Switch(
                    value=self.parent_issue is not None, id="create_sub_issue"
                )
            if show_parent:
                parent_box = Vertical(id="parent_issue_box")
                parent_box.display = not show_switch or self.parent_issue is not None
                with parent_box:
                    yield Label(__("🔗 Parent Issue # (optional Sub-issue)"))
                    yield Input(
                        value=self._parent_prefill,
                        placeholder=__(
                            "Optional: parent issue number or URL (e.g. 123 or https://github.com/owner/repo/issues/123)"
                        ),
                        id="parent_issue",
                    )

            yield Label(__("📝 Issue Body"))
            yield TextArea(text=self.issue_data.get("corpo", ""), id="issue_body")
        yield Footer()

    def on_switch_changed(self, event: Switch.Changed) -> None:
        """Reveals or hides the parent issue field with the sub-issue switch."""
        if event.switch.id == "create_sub_issue":
            self._set_parent_box_visible(event.value)

    def _set_parent_box_visible(self, visible: bool) -> None:
        try:
            self.query_one("#parent_issue_box", Vertical).display = visible
        except Exception:
            pass

    def _subissue_switch_on(self) -> bool:
        """True when the form's sub-issue switch asks for a parent link."""
        try:
            return bool(self.query_one("#create_sub_issue", Switch).value)
        except Exception:
            return False

    def action_show_help(self):
        """F1 button action: Displays the help modal."""
        self.push_screen(HelpScreen())

    def action_save_local(self):
        """F2 button action: Saves the content to a local markdown file."""
        title_input = self.query_one("#issue_title", Input)
        body_input = self.query_one("#issue_body", TextArea)

        branch_name = get_current_branch().replace("/", "-").replace("\\", "-")
        current_time = datetime.now().strftime("%Y%m%d%H%M%S")

        output_filename = resolve_output_path(
            "OUTPUT_FILE_NAME_ISSUE",
            "{branch}_{datetime}_ISSUE.md",
            branch_name,
            current_time,
        )

        md_content = f"# {title_input.value}\n\n{body_input.text}"

        try:
            with open(output_filename, "w", encoding="utf-8") as f:
                f.write(md_content)
            self.final_message = __(
                "✅ Issue saved locally: {output_filename}",
                output_filename=output_filename,
            )
            self.final_action = "saved"
        except Exception as e:
            self.final_message = __("❌ Error saving file: {error}", error=str(e))
            self.final_action = "error"

        self.exit()

    def action_create_issue(self):
        """F3 button action: Sends the issue via the SCM provider API."""
        from src.metrics import log_command_metric

        title_input = self.query_one("#issue_title", Input)
        body_input = self.query_one("#issue_body", TextArea)
        self._pending_parent_issue, self._pending_parent_repo = (
            self._requested_parent_issue()
        )
        provider_name = getattr(self.provider, "name", "github") if self.provider else "github"
        metric_cmd = f"issue:{provider_name}_create"

        if not self.repo_info:
            self.final_message = __(
                "❌ Remote repository not identified to create the issue via API."
            )
            self.final_action = "error"
            log_command_metric(
                command=metric_cmd, status="error", provider=provider_name
            )
            self.exit()
            return

        github_flow = provider_is_github(self.provider)
        label = provider_display_name(self.provider)

        try:
            result = self.provider.create_issue(
                self.repo_ref,
                IssueRequest(title=title_input.value, description=body_input.text),
            )
            if github_flow:
                self.final_message = __(
                    "✅ Issue successfully created on GitHub:\n👉 {issue_url}",
                    issue_url=result.url,
                )
            else:
                self.final_message = __(
                    "✅ Issue successfully created on {provider}:\n👉 {issue_url}",
                    provider=label,
                    issue_url=result.url,
                )
            if self.learn_more_doc:
                doc_url = get_doc_url(self.learn_more_doc)
                self.final_message += f"\n📖 {__('Learn more:')} {doc_url}"
            self.final_action = "created"
            log_command_metric(
                command=metric_cmd, status="success", provider=provider_name
            )

            cross_repo_parent = (
                self._pending_parent_issue is not None
                and self._pending_parent_repo is not None
            )
            if (
                not cross_repo_parent
                and resolve_issue_transfer_enabled()
                and self.provider is not None
            ):
                try:
                    repos = self.provider.list_transferable_repos(self.repo_ref)
                except ScmNotSupportedError:
                    repos = []
                except Exception as exc:
                    repos = []
                    self.final_message += "\n\n" + __(
                        "⚠️ Could not list destination repositories for transfer: {error}",
                        error=str(exc),
                    )
                if repos:
                    self._pending_issue_result = result
                    self._pending_issue_title = title_input.value
                    self.push_screen(
                        TransferIssueScreen(result, repos),
                        callback=self._on_transfer_choice,
                    )
                    return

            self._finalize_created_issue(result, title_input.value)
        except ScmNotSupportedError:
            # Forges without an issue API (Azure DevOps): save locally (F2).
            self.final_message = __(
                "{provider} does not support API issue creation. Save it locally (F2) and open it on the website.",
                provider=label,
            )
            self.final_action = "error"
            log_command_metric(
                command=metric_cmd, status="error", provider=provider_name
            )
        except ScmProviderError as e:
            if e.http_status == 401:
                if github_flow:
                    self.final_message = __(
                        "🔐 GitHub token expired or invalid. You'll be prompted for a new one."
                    )
                else:
                    self.final_message = __(
                        "🔐 {provider} token expired or invalid. You'll be prompted for a new one.",
                        provider=label,
                    )
                self.final_action = "reauth"
                self.needs_new_token = True
                log_command_metric(
                    command=metric_cmd, status="reauth", provider=provider_name
                )
            elif e.http_status > 0:
                if github_flow:
                    self.final_message = __(
                        "❌ GitHub API Error ({status_code}): {response_text}",
                        status_code=e.http_status,
                        response_text=e.message,
                    )
                else:
                    self.final_message = __(
                        "❌ {provider} API Error ({status_code}): {response_text}",
                        provider=label,
                        status_code=e.http_status,
                        response_text=e.message,
                    )
                self.final_action = "error"
                log_command_metric(
                    command=metric_cmd,
                    status="error",
                    provider=provider_name,
                    http_status=e.http_status,
                )
            else:
                # Network failure — e.message is already localized by the provider.
                if github_flow:
                    self.final_message = __(
                        "❌ Failed to connect to GitHub: {error}", error=e.message
                    )
                else:
                    self.final_message = "❌ " + __(
                        "Failed to connect to {provider}: {error}",
                        provider=label,
                        error=e.message,
                    )
                self.final_action = "error"
                log_command_metric(
                    command=metric_cmd, status="error", provider=provider_name
                )
        except Exception as e:
            # Unexpected bug — degrade like the legacy inline-POST catch-all.
            if github_flow:
                self.final_message = __(
                    "❌ Failed to connect to GitHub: {error}", error=str(e)
                )
            else:
                self.final_message = "❌ " + __(
                    "Failed to connect to {provider}: {error}",
                    provider=label,
                    error=str(e),
                )
            self.final_action = "error"
            log_command_metric(
                command=metric_cmd, status="error", provider=provider_name
            )

        self.exit()

    @staticmethod
    def _parse_parent_value(raw) -> tuple[int | None, RepoRef | None]:
        """Parse a parent issue number, #number, or GitHub issue URL."""
        if isinstance(raw, int):
            return (raw, None) if raw > 0 else (None, None)
        text = str(raw or "").strip()
        if not text:
            return None, None
        if "://" in text:
            parsed = parse_issue_url(text)
            if parsed is None:
                return None, None
            repo, number = parsed
            return number, repo
        try:
            num = int(text.lstrip("#"))
        except ValueError:
            return None, None
        return (num, None) if num > 0 else (None, None)

    def _normalize_parent_repo(self, repo: RepoRef | None) -> RepoRef | None:
        """Treat a parent URL pointing at the current repository as same-repo."""
        if repo is None:
            return None
        if (
            self.repo_ref is not None
            and repo.display.lower() == self.repo_ref.display.lower()
        ):
            return None
        return repo

    def _parse_parent_input(self) -> tuple[int | None, RepoRef | None]:
        """Read and validate the optional #parent_issue widget value."""
        try:
            raw = self.query_one("#parent_issue", Input).value
        except Exception:
            return self.parent_issue, self._initial_parent_repo
        return self._parse_parent_value(raw)

    def _requested_parent_issue(self) -> tuple[int | None, RepoRef | None]:
        """Parent number and repo the form asks to link, or (None, None)."""
        if self._subissue_switch_enabled and not self._subissue_switch_on():
            self._subissue_parent_invalid = False
            return None, None
        parent, parent_repo = self._parse_parent_input()
        parent_repo = self._normalize_parent_repo(parent_repo)
        self._subissue_parent_invalid = (
            self._subissue_switch_enabled and parent is None
        )
        return parent, parent_repo

    def _link_sub_issue_if_requested(self, result, dest_ref: RepoRef) -> None:
        """Link the created issue to a parent issue and optionally clear Project items."""
        if self.provider is None:
            return
        parent_num = self._pending_parent_issue
        parent_repo = self._pending_parent_repo
        if parent_num:
            parent_ref = (
                f"{parent_repo.display}#{parent_num}"
                if parent_repo is not None
                else f"#{parent_num}"
            )
            try:
                if parent_repo is not None:
                    self.provider.add_sub_issue(
                        dest_ref,
                        parent_num,
                        result.number,
                        parent_repo=parent_repo,
                    )
                else:
                    self.provider.add_sub_issue(dest_ref, parent_num, result.number)
                self.final_message += "\n" + __(
                    "🔗 Linked as sub-issue of {parent_ref}",
                    parent_ref=parent_ref,
                )
            except ScmNotSupportedError as exc:
                self.final_message += "\n\n" + __(
                    "⚠️ Issue created, but sub-issue linking is not supported: {error}",
                    error=exc.message,
                )
            except ScmProviderError as exc:
                self.final_message += "\n\n" + __(
                    "⚠️ Issue created, but failed to link as sub-issue of {parent_ref}: {error}",
                    parent_ref=parent_ref,
                    error=exc.message,
                )
        elif self._subissue_parent_invalid:
            self.final_message += "\n\n" + __(
                "⚠️ Sub-issue requested, but the parent issue number or URL is missing or invalid; the issue was created without the link."
            )
        if self.remove_from_projects:
            try:
                removed = 0
                for _ in range(2):
                    if self.project_cleanup_delay > 0:
                        time.sleep(self.project_cleanup_delay)
                    batch = self.provider.remove_issue_from_projects(
                        dest_ref, result.number
                    )
                    removed += batch
                    if batch == 0 and removed > 0:
                        break
                if removed:
                    self.final_message += "\n" + __(
                        "🧹 Removed from {count} Project board(s).",
                        count=removed,
                    )
            except (ScmNotSupportedError, ScmProviderError) as exc:
                self.final_message += "\n\n" + __(
                    "⚠️ Issue created, but failed to remove from Project boards: {error}",
                    error=exc.message,
                )

    def _finalize_created_issue(self, result, title, target_ref=None, origin_repo=None):
        """Record the created (or transferred) issue for PR auto-close."""
        dest_ref = target_ref or self.repo_ref
        self._link_sub_issue_if_requested(result, dest_ref)
        if not self.record_in_registry:
            return
        outcome = register_created_issue(
            self.provider,
            dest_ref,
            result,
            title,
            self.branch,
            origin_repo=origin_repo,
        )
        if outcome.recorded:
            if outcome.gitignore_updated:
                self.final_message += "\n\n" + __(
                    "ℹ️ Added {entry} to .gitignore so the local issue record stays out of the repository.",
                    entry=GITIGNORE_ENTRY,
                )
        elif outcome.skipped_reason not in ("", "no-provider", "not-github"):
            self.final_message += "\n\n" + __(
                "⚠️ The issue was created, but it could not be recorded locally for automatic closure: {error}",
                error=outcome.error or outcome.skipped_reason,
            )

    def _on_transfer_choice(self, target: TransferTargetRepo | None) -> None:
        """Handle the destination repository picked in TransferIssueScreen."""
        result = self._pending_issue_result
        title = self._pending_issue_title
        if result is None:
            self.exit()
            return

        if target is None:
            self._finalize_created_issue(result, title)
            self.exit()
            return

        label = provider_display_name(self.provider)
        try:
            moved = self.provider.transfer_issue(self.repo_ref, result.number, target)
            target_ref = RepoRef(
                raw=target.full_name,
                workspace=target.owner,
                name=target.name,
                provider=target.provider,
            )
            doc_url = get_doc_url("issue-transfer.md")
            self.final_message += "\n\n" + __(
                "📦 Issue transferred to {repo} on {provider}:\n👉 {issue_url}\n📖 Learn more: {doc_url}",
                repo=target.full_name,
                provider=label,
                issue_url=moved.url,
                doc_url=doc_url,
            )
            self._finalize_created_issue(
                moved,
                title,
                target_ref=target_ref,
                origin_repo=self.repo_ref.display,
            )
        except Exception as exc:
            self.final_message += "\n\n" + __(
                "⚠️ The issue was created, but could not be transferred to {repo}: {error}",
                repo=target.full_name,
                error=str(exc),
            )
            self._finalize_created_issue(result, title)

        self.exit()
