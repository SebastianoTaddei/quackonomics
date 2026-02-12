import datetime

from textual.app import ComposeResult
from textual.containers import HorizontalGroup, VerticalGroup
from textual.widgets import DataTable, Select

from quackonomics.core.db import db
from quackonomics.core import queries
from quackonomics.tui.widgets import DatePicker


class Transactions(VerticalGroup):
    DEFAULT_CSS = """
    Transactions > HorizontalGroup {
        padding: 1;
    }
    """

    def compose(self) -> ComposeResult:
        with HorizontalGroup(id="dates"):
            yield DatePicker(label="Start date", id="start")
            yield DatePicker(label="End date", id="end")
        yield DataTable(id="table", zebra_stripes=True, cursor_type="row")

    def on_mount(self) -> None:
        today = datetime.date.today()
        start = today.replace(day=1)
        self.query_one("#start", DatePicker).date = start
        self.query_one("#end", DatePicker).date = today

        columns, rows = db.execute(queries.get_transactions_between(start, today))

        table = self.query_one("#table", DataTable)
        table.clear(columns=True)
        table.add_columns(*columns[1:])
        for row in rows:
            table.add_row(*row[1:], key=row[0])

    def on_show(self) -> None:
        self.refresh_table()

    def refresh_table(self) -> None:
        start = self.query_one("#start", DatePicker).date
        end = self.query_one("#end", DatePicker).date

        _, rows = db.execute(queries.get_transactions_between(start, end))

        table = self.query_one("#table", DataTable)
        table.clear()
        for row in rows:
            table.add_row(*row[1:], key=row[0])

    def on_select_changed(self, event: Select.Changed) -> None:
        if event.select.id in {"year", "month", "day"}:
            self.refresh_table()

    def get_selected_row_id(self) -> str | None:
        table = self.query_one(DataTable)
        row_key, _ = table.coordinate_to_cell_key(table.cursor_coordinate)
        return row_key.value

    def get_date_range(self) -> tuple[datetime.date, datetime.date]:
        start = self.query_one("#start", DatePicker).date
        end = self.query_one("#end", DatePicker).date

        return start, end
