from enum import Enum

from textual.app import ComposeResult
from textual.containers import Grid
from textual.screen import ModalScreen
from textual.widgets import Label, Button, Input, Select

from quackonomics.core.db import db
from quackonomics.core.enums import TransactionCategory
from quackonomics.core import queries


class AddRecurrentExpenseResult(Enum):
    OK = "ok"
    NO_ACCOUNTS = "No accounts found, add one first"


class AddRecurrentExpense(ModalScreen[AddRecurrentExpenseResult]):
    CSS_PATH = "add_recurrent_expense.tcss"

    BINDINGS = [("escape", "close")]

    def compose(self) -> ComposeResult:
        yield Grid(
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
                Button("Add Recurrent Expense", id="submit", variant="primary"),
                Button("Cancel", id="cancel"),
                id="buttons",
            ),
            id="dialog",
        )

    def on_mount(self) -> None:
        _, accounts = db.execute(queries.get_accounts())
        if len(accounts) == 0:
            self.dismiss(AddRecurrentExpenseResult.NO_ACCOUNTS)
            return

        self.query_one("#account", Select).set_options(
            [(account[0], account[0]) for account in accounts]
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        match event.button.id:
            case "cancel":
                self.dismiss(AddRecurrentExpenseResult.OK)
            case "submit":
                db.execute(
                    queries.add_recurrent_expense(
                        amount=float(self.query_one("#amount", Input).value),
                        description=self.query_one("#description", Input).value,
                        account=str(self.query_one("#account", Select).value),
                        category=TransactionCategory(
                            self.query_one("#category", Select).value
                        ),
                    ),
                )

                self.dismiss(AddRecurrentExpenseResult.OK)
            case _:
                pass

    def action_close(self) -> None:
        self.dismiss(AddRecurrentExpenseResult.OK)
