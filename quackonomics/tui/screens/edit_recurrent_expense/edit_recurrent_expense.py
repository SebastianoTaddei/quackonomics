from enum import Enum
from uuid import UUID

from textual.app import ComposeResult
from textual.containers import Grid
from textual.screen import ModalScreen
from textual.widgets import Label, Button, Input, Select

from quackonomics.core.db import db
from quackonomics.core.enums import TransactionCategory
from quackonomics.core import queries
from quackonomics.tui.screens import Confirmation


class EditRecurrentExpenseResult(Enum):
    OK = "ok"
    NO_ROW_ID = "No row ID was given"
    NO_RECURRENT = "No recurrent expense found"
    NO_ACCOUNTS = "No accounts found, add one first"
    TRANSACTION_TYPE_ERROR = "Some data was not of the correct type"


class EditRecurrentExpense(ModalScreen[EditRecurrentExpenseResult]):
    CSS_PATH = "edit_recurrent_expense.tcss"

    BINDINGS = [("escape", "close")]

    row_id: UUID | None

    def __init__(self, row_id: UUID | None) -> None:
        super().__init__()

        self.row_id = row_id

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
                Button("Edit Recurrent Expense", id="submit", variant="primary"),
                Button("Delete Recurrent Expense", id="delete", variant="error"),
                Button("Cancel", id="cancel"),
                id="buttons",
            ),
            id="dialog",
        )

    def on_mount(self) -> None:
        if self.row_id is None:
            self.dismiss(EditRecurrentExpenseResult.NO_ROW_ID)
            return

        _, recurrent = db.execute(queries.get_recurrent_expense(self.row_id))
        if len(recurrent) == 0 or len(recurrent[0]) == 0:
            self.dismiss(EditRecurrentExpenseResult.NO_RECURRENT)
            return
        _, accounts = db.execute(queries.get_accounts())
        if len(accounts) == 0:
            self.dismiss(EditRecurrentExpenseResult.NO_ACCOUNTS)
            return

        self.query_one("#account", Select).set_options(
            [(account[0], account[0]) for account in accounts]
        )

        recurrent = recurrent[0]
        description = recurrent[2]
        amount = recurrent[1]
        account = recurrent[3]
        category = recurrent[4]

        assert isinstance(description, str)
        assert isinstance(amount, float)
        assert isinstance(account, str)
        assert isinstance(category, str)

        self.query_one("#description", Input).value = description
        self.query_one("#amount", Input).value = str(amount)
        self.query_one("#account", Select).set_options(
            [(account[0], account[0]) for account in accounts]
        )
        self.query_one("#account", Select).value = account
        self.query_one("#category", Select).value = category

    def on_button_pressed(self, event: Button.Pressed) -> None:
        match event.button.id:
            case "submit":
                if self.row_id is None:
                    self.dismiss(EditRecurrentExpenseResult.NO_ROW_ID)
                    return

                db.execute(
                    queries.edit_recurrent_expense(
                        id=self.row_id,
                        amount=float(self.query_one("#amount", Input).value),
                        description=self.query_one("#description", Input).value,
                        account=str(self.query_one("#account", Select).value),
                        category=TransactionCategory(
                            self.query_one("#category", Select).value
                        ),
                    )
                )

                self.dismiss(EditRecurrentExpenseResult.OK)
            case "delete":
                if self.row_id is None:
                    self.dismiss(EditRecurrentExpenseResult.NO_ROW_ID)
                    return

                def check_confirmation(confirm: bool | None) -> None:
                    if confirm and self.row_id is not None:
                        db.execute(queries.delete_recurrent_expense(id=self.row_id))
                        self.dismiss(EditRecurrentExpenseResult.OK)

                self.app.push_screen(
                    Confirmation("Are you sure you want to delete it?"),
                    callback=check_confirmation,
                )

            case "cancel":
                self.dismiss(EditRecurrentExpenseResult.OK)
            case _:
                pass

    def action_close(self) -> None:
        self.dismiss(EditRecurrentExpenseResult.OK)
