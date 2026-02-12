from textual.app import ComposeResult
from textual.containers import Grid
from textual.screen import ModalScreen
from textual.widgets import Label, Button, Input, Select

from quackonomics.core.db import db
from quackonomics.core.enums import AccountKind
from quackonomics.core import queries


class AddAccount(ModalScreen):
    CSS_PATH = "add_account.tcss"

    BINDINGS = [("escape", "close")]

    def compose(self) -> ComposeResult:
        yield Grid(
            Label("Name:"),
            Input(placeholder="Bank", id="name", type="text"),
            Label("Kind:"),
            Select(
                [(e.name, e.value) for e in AccountKind],
                id="kind",
                allow_blank=False,
            ),
            Grid(
                Button("Add Account", id="submit", variant="primary"),
                Button("Cancel", id="cancel"),
                id="buttons",
            ),
            id="dialog",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        match event.button.id:
            case "submit":
                db.execute(
                    queries.add_account(
                        name=self.query_one("#name", Input).value,
                        kind=AccountKind(self.query_one("#kind", Select).value),
                    )
                )
        self.dismiss()

    def action_close(self) -> None:
        self.dismiss()
