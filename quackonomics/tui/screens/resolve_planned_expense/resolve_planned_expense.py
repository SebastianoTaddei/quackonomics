import datetime
from enum import Enum
from uuid import UUID

from textual.app import ComposeResult
from textual.containers import Grid
from textual.screen import ModalScreen
from textual.widgets import Label, Button

from quackonomics.core.db import db
from quackonomics.core import queries
from quackonomics.core.enums import TransactionCategory, TransactionSource


class ResolvePlannedExpenseResult(Enum):
    OK = "ok"
    NO_ROW_ID = "No row ID was given"
    NO_PLANNED = "No planned expense found"
    NOT_DUE = "This planned expense is not due"


class ResolvePlannedExpense(ModalScreen[ResolvePlannedExpenseResult]):
    CSS_PATH = "resolve_planned_expense.tcss"

    BINDINGS = [("escape", "close")]

    row_id: UUID | None

    def __init__(self, row_id: UUID | None) -> None:
        super().__init__()

        self.row_id = row_id

    def compose(self) -> ComposeResult:
        yield Grid(
            Label("Are you sure you want to resolve this?", id="message"),
            Grid(
                Button("Resolve", id="submit", variant="primary"),
                Button("Cancel", id="cancel"),
                id="buttons",
            ),
            id="dialog",
        )

    def on_mount(self) -> None:
        if self.row_id is None:
            self.dismiss(ResolvePlannedExpenseResult.NO_ROW_ID)
            return

        _, planned = db.execute(queries.get_planned_expense(self.row_id))
        if len(planned) == 0 or len(planned[0]) == 0:
            self.dismiss(ResolvePlannedExpenseResult.NO_PLANNED)
            return

        is_due = planned[0][6]
        assert isinstance(is_due, bool)
        if not is_due:
            self.dismiss(ResolvePlannedExpenseResult.NOT_DUE)
            return

    def on_button_pressed(self, event: Button.Pressed) -> None:
        match event.button.id:
            case "submit":
                if self.row_id is None:
                    self.dismiss(ResolvePlannedExpenseResult.NO_ROW_ID)
                    return

                _, planned = db.execute(queries.get_planned_expense(self.row_id))

                planned = planned[0]
                id = planned[0]
                duedate = planned[1]
                amount = planned[2]
                description = planned[3]
                account = planned[4]
                category = planned[5]

                assert isinstance(id, UUID)
                assert isinstance(duedate, datetime.date)
                assert isinstance(description, str)
                assert isinstance(amount, float)
                assert isinstance(account, str)
                assert isinstance(category, str)

                db.execute(queries.start_batch())
                db.execute(
                    queries.add_transaction(
                        date=duedate,
                        amount=amount,
                        description=description,
                        account=account,
                        category=TransactionCategory(category),
                        source=TransactionSource.planned,
                    )
                )
                db.execute(queries.delete_planned_expense(id=id))
                db.execute(queries.commit_batch())

                self.dismiss(ResolvePlannedExpenseResult.OK)

            case "cancel":
                self.dismiss(ResolvePlannedExpenseResult.OK)
            case _:
                pass

    def action_close(self) -> None:
        self.dismiss(ResolvePlannedExpenseResult.OK)
