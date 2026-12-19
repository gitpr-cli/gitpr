"""Modal screen for transferring a newly created issue to another repository."""

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Label, Select

from src.i18n import __
from src.infrastructure.scm.base import IssueResult, TransferTargetRepo

NO_TRANSFER_VALUE = "__none__"


def build_transfer_options(repos: list[TransferTargetRepo]) -> list[tuple[str, str]]:
    """Build Select options: keep-here default, same-owner first, then others."""
    options: list[tuple[str, str]] = [
        (__("Do not transfer (keep in this repository)"), NO_TRANSFER_VALUE)
    ]
    ordered = sorted(repos, key=lambda r: (not r.same_owner, r.full_name.casefold()))
    for repo in ordered:
        prefix = "★ " if repo.same_owner else ""
        options.append((f"{prefix}{repo.full_name}", repo.id))
    return options


class TransferIssueScreen(ModalScreen[TransferTargetRepo | None]):
    """Presents a Select of candidate repositories after an issue is created."""

    CSS = """
    TransferIssueScreen {
        align: center middle;
    }
    #transfer_dialog {
        width: 78;
        height: auto;
        padding: 1 2;
        background: $surface;
        border: tall $accent;
    }
    #transfer_title {
        text-style: bold;
        color: $accent;
        margin-bottom: 1;
    }
    #transfer_subtitle {
        margin-bottom: 1;
    }
    #transfer_select {
        width: 100%;
        margin-bottom: 1;
    }
    #transfer_buttons {
        height: auto;
        align: right middle;
    }
    #transfer_buttons Button {
        margin-left: 1;
    }
    """

    BINDINGS = [
        Binding("escape", "skip", __("Do not transfer")),
    ]

    def __init__(self, issue: IssueResult, repos: list[TransferTargetRepo], **kwargs):
        super().__init__(**kwargs)
        self.issue = issue
        self.repos = list(repos)
        self._repos_by_id = {repo.id: repo for repo in self.repos}

    def compose(self) -> ComposeResult:
        with Vertical(id="transfer_dialog"):
            yield Label(
                __("Transfer Issue #{number}", number=self.issue.number),
                id="transfer_title",
            )
            yield Label(
                __(
                    "Issue created: {url}\nChoose a destination repository (★ = same owner) or keep it here:",
                    url=self.issue.url,
                ),
                id="transfer_subtitle",
            )
            yield Select(
                options=build_transfer_options(self.repos),
                value=NO_TRANSFER_VALUE,
                allow_blank=False,
                id="transfer_select",
            )
            with Horizontal(id="transfer_buttons"):
                yield Button(__("Do not transfer"), id="transfer_skip")
                yield Button(__("Confirm"), variant="primary", id="transfer_confirm")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "transfer_skip":
            self.dismiss(None)
            return
        if event.button.id == "transfer_confirm":
            select = self.query_one("#transfer_select", Select)
            selected = select.value
            if not selected or selected == NO_TRANSFER_VALUE:
                self.dismiss(None)
                return
            self.dismiss(self._repos_by_id.get(str(selected)))

    def action_skip(self) -> None:
        self.dismiss(None)
