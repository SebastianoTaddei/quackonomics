from enum import Enum

from textual.app import ComposeResult
from textual.containers import Grid
from textual.screen import ModalScreen
from textual.widgets import Label, Button, Input, Select

from quackonomics.core.db import db
from quackonomics.core.enums import TransactionCategory, TransactionSource
from quackonomics.core import queries
from quackonomics.tui.widgets import DatePicker


class AddTransactionResult(Enum):
    OK = "ok"
    NO_ACCOUNTS = "No accounts found, add one first"


class AddTransaction(ModalScreen[AddTransactionResult]):
    CSS_PATH = "add_transaction.tcss"

    BINDINGS = [("escape", "close")]

    def compose(self) -> ComposeResult:
        yield Grid(
            Label("Date:"),
            DatePicker(id="date"),
            Label("Description:"),
            Input(placeholder="Buy groceries", id="description", type="text"),
            Label("Amount:"),
            Input(placeholder="12.50€", id="amount", type="number"),
            Label("Account:"),
            Select([("No accounts", "No accounts")], id="account", allow_blank=False),
            Label("Category:"),
            Select(
                [(e.name, e.value) for e in TransactionCategory],
                id="category",
                allow_blank=False,
            ),
            Grid(
                Button("Add Transaction", id="submit", variant="primary"),
                Button("Cancel", id="cancel"),
                id="buttons",
            ),
            id="dialog",
        )

    def on_mount(self) -> None:
        _, accounts = db.execute(queries.get_accounts())
        if len(accounts) == 0:
            self.dismiss(AddTransactionResult.NO_ACCOUNTS)
            return

        self.query_one("#account", Select).set_options(
            [(account[0], account[0]) for account in accounts]
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        match event.button.id:
            case "cancel":
                self.dismiss(AddTransactionResult.OK)
            case "submit":
                db.execute(
                    queries.add_transaction(
                        date=self.query_one("#date", DatePicker).date,
                        amount=float(self.query_one("#amount", Input).value),
                        description=self.query_one("#description", Input).value,
                        account=str(self.query_one("#account", Select).value),
                        category=TransactionCategory(
                            self.query_one("#category", Select).value
                        ),
                        source=TransactionSource.manual,
                    )
                )

                self.clear()
            case _:
                pass

    def action_close(self) -> None:
        self.dismiss(AddTransactionResult.OK)

    def clear(self) -> None:
        self.query_one("#date", DatePicker).clear()
        self.query_one("#description", Input).clear()
        self.query_one("#amount", Input).clear()
