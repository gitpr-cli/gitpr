"""Terminal Interface for selecting an existing Pull Request to create an Issue."""

from typing import Optional

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Input, Label, OptionList, Select
from textual.widgets.option_list import Option

from src.i18n import __
from src.infrastructure.scm.base import PullRequestResult

DEFAULT_PR_LIST_LIMIT = 30

STATE_FILTER_OPTIONS = [
    ("all", __("All states")),
    ("open", __("Open")),
    ("merged", __("Merged")),
    ("closed", __("Closed")),
]


def pr_display_state(pr: PullRequestResult) -> str:
    """Normalizes a forge-specific PR state into open/merged/closed."""
    if getattr(pr, "merged_at", ""):
        return "merged"
    raw = (getattr(pr, "state", "") or "").strip().lower()
    if raw in ("open", "opened", "active"):
        return "open"
    if raw in ("merged", "completed"):
        return "merged"
    if raw in ("closed", "declined", "superseded", "abandoned"):
        return "closed"
    return raw or "unknown"


def pr_sort_key(pr: PullRequestResult) -> str:
    """Best ISO-8601 date string for sorting PRs newest-first."""
    return (
        getattr(pr, "merged_at", "")
        or getattr(pr, "closed_at", "")
        or getattr(pr, "created_at", "")
        or ""
    )


def format_pr_option_label(pr: PullRequestResult) -> str:
    """Human-readable label for a PR row in the picker list."""
    state = pr_display_state(pr)
    title = (getattr(pr, "title", "") or "").strip() or __("(no title)")
    branches = ""
    src = getattr(pr, "source_branch", "") or ""
    dst = getattr(pr, "target_branch", "") or ""
    if src or dst:
        branches = f" ({src} -> {dst})"
    date_raw = pr_sort_key(pr)
    date_str = f" {date_raw[:10]}" if date_raw else ""
    return f"#{pr.number} [{state}] {title}{branches}{date_str}"


def filter_pull_requests(
    prs: list[PullRequestResult],
    query: str = "",
    state_filter: str = "all",
) -> list[PullRequestResult]:
    """Filters PRs locally by normalized state and free-text query."""
    norm_state = (state_filter or "all").strip().lower()
    norm_query = (query or "").strip().casefold()

    filtered = []
    for pr in prs:
        display_state = pr_display_state(pr)
        if norm_state != "all" and display_state != norm_state:
            continue
        if norm_query:
            haystack = " ".join(
                [
                    str(getattr(pr, "number", "")),
                    f"#{getattr(pr, 'number', '')}",
                    display_state,
                    getattr(pr, "title", "") or "",
                    getattr(pr, "source_branch", "") or "",
                    getattr(pr, "target_branch", "") or "",
                ]
            ).casefold()
            if norm_query not in haystack:
                continue
        filtered.append(pr)
    return filtered


class PrPickerApp(App):
    """Interactive TUI picker to select an existing Pull Request."""

    TITLE = __("GitPR - Select Pull Request")
    ENABLE_COMMAND_PALETTE = False

    CSS = """
    #pr_controls {
        height: auto;
        margin: 1 0;
    }
    #pr_filter {
        width: 1fr;
        margin-right: 1;
    }
    #pr_state_filter {
        width: 24;
    }
    #pr_list {
        height: 1fr;
        border: solid $accent;
    }
    #pr_status {
        margin-top: 1;
        color: $text-muted;
    }
    #pr_buttons {
        height: auto;
        align: right middle;
        margin-top: 1;
    }
    #pr_buttons Button {
        margin-left: 1;
    }
    """

    BINDINGS = [
        Binding("enter", "select_pr", __("Select PR")),
        Binding("escape", "cancel", __("Cancel")),
    ]

    def __init__(
        self,
        pull_requests: list[PullRequestResult],
        repo_info: str = "",
        limit: int = DEFAULT_PR_LIST_LIMIT,
        **kwargs,
    ):
        super().__init__(**kwargs)
        ordered = sorted(pull_requests, key=pr_sort_key, reverse=True)
        self.all_prs = ordered[:limit] if limit and limit > 0 else ordered
        self.filtered_prs = list(self.all_prs)
        self.selected_pr: Optional[PullRequestResult] = None
        self.sub_title = repo_info if repo_info else __("Local Repository")

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Vertical():
            yield Label(
                __("Select a Pull Request to generate a retroactive Issue:")
            )
            with Horizontal(id="pr_controls"):
                yield Input(
                    placeholder=__("Filter by #number, title, branch or state..."),
                    id="pr_filter",
                )
                yield Select(
                    options=[(label, value) for value, label in STATE_FILTER_OPTIONS],
                    value="all",
                    allow_blank=False,
                    id="pr_state_filter",
                )
            yield OptionList(id="pr_list")
            yield Label("", id="pr_status")
            with Horizontal(id="pr_buttons"):
                yield Button(__("Cancel"), id="pr_cancel")
                yield Button(__("Select PR"), variant="primary", id="pr_confirm")
        yield Footer()

    def on_mount(self) -> None:
        self._refresh_list()
        self.query_one("#pr_list", OptionList).focus()

    def _refresh_list(self) -> None:
        query = self.query_one("#pr_filter", Input).value
        state_val = self.query_one("#pr_state_filter", Select).value
        state_filter = str(state_val) if state_val else "all"

        self.filtered_prs = filter_pull_requests(
            self.all_prs, query=query, state_filter=state_filter
        )
        option_list = self.query_one("#pr_list", OptionList)
        option_list.clear_options()

        for idx, pr in enumerate(self.filtered_prs):
            option_list.add_option(Option(format_pr_option_label(pr), id=str(idx)))

        if self.filtered_prs:
            option_list.highlighted = 0

        status_label = self.query_one("#pr_status", Label)
        status_label.update(
            __(
                "Showing {shown} of {total} pull request(s).",
                shown=len(self.filtered_prs),
                total=len(self.all_prs),
            )
        )

    def on_input_changed(self, event: Input.Changed) -> None:
        if event.input.id == "pr_filter":
            self._refresh_list()

    def on_select_changed(self, event: Select.Changed) -> None:
        if event.select.id == "pr_state_filter":
            self._refresh_list()

    def on_option_list_option_selected(
        self, event: OptionList.OptionSelected
    ) -> None:
        self._confirm_index(event.option_index)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "pr_cancel":
            self.action_cancel()
            return
        if event.button.id == "pr_confirm":
            self.action_select_pr()

    def _confirm_index(self, index: Optional[int]) -> None:
        if index is None or index < 0 or index >= len(self.filtered_prs):
            return
        self.selected_pr = self.filtered_prs[index]
        self.exit(self.selected_pr)

    def action_select_pr(self) -> None:
        option_list = self.query_one("#pr_list", OptionList)
        self._confirm_index(option_list.highlighted)

    def action_cancel(self) -> None:
        self.selected_pr = None
        self.exit(None)
