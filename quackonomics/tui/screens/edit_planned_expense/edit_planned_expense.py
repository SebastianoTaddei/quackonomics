import datetime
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
from quackonomics.tui.widgets import DatePicker


class EditPlannedExpenseResult(Enum):
    OK = "ok"
    NO_ROW_ID = "No row ID was given"
    NO_PLANNED = "No planned expense found"
    NO_ACCOUNTS = "No accounts found, add one first"
    TRANSACTION_TYPE_ERROR = "Some data was not of the correct type"


class EditPlannedExpense(ModalScreen[EditPlannedExpenseResult]):
    CSS_PATH = "edit_planned_expense.tcss"

    BINDINGS = [("escape", "close")]

    row_id: UUID | None

    def __init__(self, row_id: UUID | None) -> None:
        super().__init__()

        self.row_id = row_id

    def compose(self) -> ComposeResult:
        yield Grid(
            Label("Due date:"),
            DatePicker(id="due_date"),
            Label("Description:"),
            Input(placeholder="Buy groceries", id="description", type="text"),
            Label("Amount:"),
            Input(placeholder="12.50€", id="expected_amount", type="number"),
            Label("Account:"),
            Select([("No accounts", "No accounts")], id="account", allow_blank=False),
            Label("Category:"),
            Select(
                [(e.name, e.value) for e in TransactionCategory],
                id="category",
                allow_blank=False,
            ),
            Grid(
                Button("Edit Planned Expense", id="submit", variant="primary"),
                Button("Delete Planned Expense", id="delete", variant="error"),
                Button("Cancel", id="cancel"),
                id="buttons",
            ),
            id="dialog",
        )

    def on_mount(self) -> None:
        if self.row_id is None:
            self.dismiss(EditPlannedExpenseResult.NO_ROW_ID)
            return

        _, planned = db.execute(queries.get_planned_expense(self.row_id))
        if len(planned) == 0 or len(planned[0]) == 0:
            self.dismiss(EditPlannedExpenseResult.NO_PLANNED)
            return
        _, accounts = db.execute(queries.get_accounts())
        if len(accounts) == 0:
            self.dismiss(EditPlannedExpenseResult.NO_ACCOUNTS)
            return

        self.query_one("#account", Select).set_options(
            [(account[0], account[0]) for account in accounts]
        )

        planned = planned[0]
        duedate = planned[1]
        description = planned[3]
        amount = planned[2]
        account = planned[4]
        category = planned[5]

        assert isinstance(duedate, datetime.date)
        assert isinstance(description, str)
        assert isinstance(amount, float)
        assert isinstance(account, str)
        assert isinstance(category, str)

        self.query_one("#due_date", DatePicker).date = duedate
        self.query_one("#description", Input).value = description
        self.query_one("#expected_amount", Input).value = str(amount)
        self.query_one("#account", Select).set_options(
            [(account[0], account[0]) for account in accounts]
        )
        self.query_one("#account", Select).value = account
        self.query_one("#category", Select).value = category

    def on_button_pressed(self, event: Button.Pressed) -> None:
        match event.button.id:
            case "submit":
                if self.row_id is None:
                    self.dismiss(EditPlannedExpenseResult.NO_ROW_ID)
                    return

                db.execute(
                    queries.edit_planned_expense(
                        id=self.row_id,
                        due_date=self.query_one("#due_date", DatePicker).date,
                        expected_amount=float(
                            self.query_one("#expected_amount", Input).value
                        ),
                        description=self.query_one("#description", Input).value,
                        account=str(self.query_one("#account", Select).value),
                        category=TransactionCategory(
                            self.query_one("#category", Select).value
                        ),
                    )
                )

                self.dismiss(EditPlannedExpenseResult.OK)
            case "delete":
                if self.row_id is None:
                    self.dismiss(EditPlannedExpenseResult.NO_ROW_ID)
                    return

                def check_confirmation(confirm: bool | None) -> None:
                    if confirm and self.row_id is not None:
                        db.execute(queries.delete_planned_expense(id=self.row_id))
                        self.dismiss(EditPlannedExpenseResult.OK)

                self.app.push_screen(
                    Confirmation("Are you sure you want to delete it?"),
                    callback=check_confirmation,
                )

            case "cancel":
                self.dismiss(EditPlannedExpenseResult.OK)
            case _:
                pass

    def action_close(self) -> None:
        self.dismiss(EditPlannedExpenseResult.OK)
