from rich.text import Text
from textual.app import ComposeResult
from textual.containers import VerticalGroup
from textual.widgets import DataTable

from quackonomics.core.db import db
from quackonomics.core import queries


class PlannedExpenses(VerticalGroup):
    def compose(self) -> ComposeResult:
        yield DataTable(id="table", zebra_stripes=True, cursor_type="cell")

    def _update_table(self, update_columns: bool) -> None:
        db.execute(queries.update_planned_expenses_is_due())
        columns, rows = db.execute(queries.get_planned_expenses())

        table = self.query_one("#table", DataTable)
        table.clear(columns=update_columns)
        if update_columns:
            table.add_columns(*columns[1:])
        for row in rows:
            is_due = row[6]
            style = "bold yellow" if is_due else ""
            styled_row = [Text(str(cell), style=style) for cell in row[1:]]
            table.add_row(*styled_row, key=row[0])

    def on_mount(self) -> None:
        self._update_table(update_columns=True)

    def on_show(self) -> None:
        self.refresh_table()

    def refresh_table(self) -> None:
        self._update_table(update_columns=False)

    def get_selected_row_id(self) -> str | None:
        table = self.query_one(DataTable)
        row_key, _ = table.coordinate_to_cell_key(table.cursor_coordinate)
        return row_key.value
