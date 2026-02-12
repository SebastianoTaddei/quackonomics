import datetime
import calendar
from textual.app import ComposeResult
from textual.widgets import Label, Select
from textual.containers import HorizontalGroup, VerticalGroup


class DatePicker(VerticalGroup):
    DEFAULT_CSS = """
    DatePicker > Select {
        height: auto;
        padding: 0 1;
    }

    DatePicker > Label {
        width: 12;
        padding: 0 1;
    }
    """

    def __init__(self, label: str | None = None, id: str | None = None) -> None:
        super().__init__(id=id)
        self.label = label
        self.start_year = 2020
        self.end_year = datetime.date.today().year + 5
        self.default_value = datetime.date.today()

    def compose(self) -> ComposeResult:
        if self.label is not None:
            yield Label(self.label, id="label")
        with HorizontalGroup(id="dates"):
            yield Select(
                [(str(y), y) for y in range(self.start_year, self.end_year + 1)],
                value=self.default_value.year,
                id="year",
                allow_blank=False,
            )
            yield Select(
                [(calendar.month_name[m], m) for m in range(1, 13)],
                value=self.default_value.month,
                id="month",
                allow_blank=False,
            )
            days = calendar.monthrange(
                self.default_value.year, self.default_value.month
            )[1]
            yield Select(
                [(str(d), d) for d in range(1, days + 1)],
                value=self.default_value.day,
                id="day",
                allow_blank=False,
            )

    @property
    def date(self) -> datetime.date:
        year = self.query_one("#year", Select).value
        month = self.query_one("#month", Select).value
        day = self.query_one("#day", Select).value
        assert isinstance(year, int)
        assert isinstance(month, int)
        assert isinstance(day, int)
        return datetime.date(year, month, day)

    @date.setter
    def date(self, value: datetime.date):
        self.query_one("#year", Select).value = value.year
        self.query_one("#month", Select).value = value.month
        days = calendar.monthrange(value.year, value.month)[1]
        day_select = self.query_one("#day", Select)
        day_select.set_options([(str(d), d) for d in range(1, days + 1)])
        day_select.value = min(value.day, days)

    def clear(self) -> None:
        self.query_one("#year", Select).value = self.default_value.year
        self.query_one("#month", Select).value = self.default_value.month
        self.query_one("#day", Select).value = self.default_value.day
