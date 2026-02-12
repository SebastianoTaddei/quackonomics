import datetime

from textual.app import ComposeResult
from textual.containers import Grid
from textual.screen import ModalScreen
from textual.widgets import Button, Markdown

from quackonomics.core.db import db
from quackonomics.core import queries


class Summary(ModalScreen):
    CSS_PATH = "summary.tcss"

    BINDINGS = [("escape", "close")]

    _start: datetime.date
    _end: datetime.date

    def __init__(self, start: datetime.date, end: datetime.date) -> None:
        super().__init__()

        self._start = start
        self._end = end

    def compose(self) -> ComposeResult:
        yield Grid(
            Markdown(id="summary"),
            Button("Ok", variant="primary", id="ok"),
            id="dialog",
        )

    def on_mount(self) -> None:
        _, rows = db.execute(
            queries.get_transaction_summary_between(self._start, self._end)
        )

        summary = rows[0]
        transactions = summary[0]
        income = Summary._format_money(summary[1])
        expenses = Summary._format_money(summary[2])
        net = Summary._format_money(summary[3])

        md = []
        md.append("## Summary\n")
        md.append(f"- Transactions: {transactions}")
        md.append(f"- Income: {income}")
        md.append(f"- Expenses: {expenses}")
        md.append(f"- Net: {net}")

        self.query_one(Markdown).update("\n".join(md))

    def on_button_pressed(self, _: Button.Pressed) -> None:
        self.dismiss()

    def action_close(self) -> None:
        self.dismiss()

    @staticmethod
    def _format_money(x: str):
        return f"{float(x):,.2f}€"
