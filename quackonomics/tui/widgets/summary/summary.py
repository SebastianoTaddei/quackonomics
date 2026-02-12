from textual.app import ComposeResult
from textual.containers import VerticalGroup
from textual.widgets import Markdown

from quackonomics.core.db import db
from quackonomics.core import queries


class Summary(VerticalGroup):
    def compose(self) -> ComposeResult:
        yield Markdown()

    def on_mount(self) -> None:
        self.refresh_summary()

    def on_show(self) -> None:
        self.refresh_summary()

    def refresh_summary(self) -> None:
        _, rows = db.execute(queries.get_accounts_totals())

        md = []
        md.append("## Account balances\n")
        md.append("| Account | Actual | Projected |")
        md.append("|---------|--------|-----------|")

        for row in rows:
            account = row[0]
            actual = Summary._format_money(row[1])
            projected = Summary._format_money(row[2])
            md.append(f"| {account} | {actual} | {projected} |")

        md.append("")

        _, rows = db.execute(queries.get_recurrent_expenses_totals())

        row = rows[0]

        md.append("## Recurrent expenses\n")
        md.append(
            f"Each month you spend **{Summary._format_money(row[1])}** "
            f"across **{row[0]}** recurrent expenses.\n"
        )

        self.query_one(Markdown).update("\n".join(md))

    @staticmethod
    def _format_money(x: str):
        return f"{float(x):,.2f}€"
