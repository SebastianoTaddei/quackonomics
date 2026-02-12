from uuid import UUID

from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, TabPane, TabbedContent

from quackonomics.tui import screens, widgets


class Quackonomics(App):
    BINDINGS = [
        ("a", "add_transaction_screen", "Add Transaction"),
        ("e", "edit_transaction_screen", "Edit Transaction"),
        ("p", "add_account_screen", "Add Account"),
        ("t", "summary_screen", "Summary"),
        ("a", "add_recurrent_expense_screen", "Add Recurrent Expense"),
        ("e", "edit_recurrent_expense_screen", "Edit Recurrent Expense"),
        ("a", "add_planned_expense_screen", "Add Planned Expense"),
        ("e", "edit_planned_expense_screen", "Edit Planned Expense"),
        ("r", "resolve_planned_expense_screen", "Resolve Planned Expense"),
        ("q", "quit_screen", "Quit"),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        with TabbedContent(initial="transactions"):
            with TabPane(title="Transactions", id="transactions"):
                yield widgets.Transactions()
            with TabPane(title="Recurrent", id="recurrent"):
                yield widgets.RecurrentExpenses()
            with TabPane(title="Planned", id="planned"):
                yield widgets.PlannedExpenses()
            with TabPane(title="Summary", id="summary"):
                yield widgets.Summary()
        yield Footer()

    def on_screen_resume(self) -> None:
        self.query_one(widgets.Transactions).refresh_table()

    def on_tabbed_content_tab_activated(self, _: TabbedContent.TabActivated) -> None:
        self.refresh_bindings()

    def check_action(self, action: str, parameters: tuple[object, ...]) -> bool | None:
        tab = self.query_one(TabbedContent).active
        match action:
            case "add_transaction_screen":
                if tab != "transactions":
                    return False
            case "edit_transaction_screen":
                if tab != "transactions":
                    return False
            case "add_account_screen":
                if tab != "transactions":
                    return False
            case "summary_screen":
                if tab != "transactions":
                    return False
            case "add_recurrent_expense_screen":
                if tab != "recurrent":
                    return False
            case "edit_recurrent_expense_screen":
                if tab != "recurrent":
                    return False
            case "add_planned_expense_screen":
                if tab != "planned":
                    return False
            case "edit_planned_expense_screen":
                if tab != "planned":
                    return False
            case "resolve_planned_expense_screen":
                if tab != "planned":
                    return False

        return True

    def action_add_transaction_screen(self):
        def check_add_transaction(result: screens.AddTransactionResult | None) -> None:
            match result:
                case None:
                    pass
                case screens.AddTransactionResult.OK:
                    self.query_one(widgets.Transactions).refresh_table()
                case _:
                    self.push_screen(screens.Error(result.value))

        self.push_screen(screens.AddTransaction(), check_add_transaction)

    def action_edit_transaction_screen(self) -> None:
        def check_edit_transaction(
            result: screens.EditTransactionResult | None,
        ) -> None:
            match result:
                case None:
                    pass
                case screens.EditTransactionResult.OK:
                    self.query_one(widgets.Transactions).refresh_table()
                case _:
                    self.push_screen(screens.Error(result.value))

        row_id = self.query_one(widgets.Transactions).get_selected_row_id()
        assert isinstance(row_id, UUID)
        self.push_screen(screens.EditTransaction(row_id=row_id), check_edit_transaction)

    def action_add_account_screen(self) -> None:
        self.push_screen(screens.AddAccount())

    def action_summary_screen(self) -> None:
        start, end = self.query_one(widgets.Transactions).get_date_range()
        self.push_screen(screens.Summary(start=start, end=end))

    def action_add_recurrent_expense_screen(self) -> None:
        def check_add_recurrent_expense(
            result: screens.AddRecurrentExpenseResult | None,
        ) -> None:
            match result:
                case None:
                    pass
                case screens.AddRecurrentExpenseResult.OK:
                    self.query_one(widgets.RecurrentExpenses).refresh_table()
                case _:
                    self.push_screen(screens.Error(result.value))

        self.push_screen(screens.AddRecurrentExpense(), check_add_recurrent_expense)

    def action_edit_recurrent_expense_screen(self) -> None:
        def check_edit_recurrent_expense(
            result: screens.EditRecurrentExpenseResult | None,
        ) -> None:
            match result:
                case None:
                    pass
                case screens.EditRecurrentExpenseResult.OK:
                    self.query_one(widgets.RecurrentExpenses).refresh_table()
                case _:
                    self.push_screen(screens.Error(result.value))

        row_id = self.query_one(widgets.RecurrentExpenses).get_selected_row_id()
        assert isinstance(row_id, UUID)
        self.push_screen(
            screens.EditRecurrentExpense(row_id=row_id), check_edit_recurrent_expense
        )

    def action_add_planned_expense_screen(self) -> None:
        def check_add_planned_expense(
            result: screens.AddPlannedExpenseResult | None,
        ) -> None:
            match result:
                case None:
                    pass
                case screens.AddPlannedExpenseResult.OK:
                    self.query_one(widgets.PlannedExpenses).refresh_table()
                case _:
                    self.push_screen(screens.Error(result.value))

        self.push_screen(screens.AddPlannedExpense(), check_add_planned_expense)

    def action_edit_planned_expense_screen(self) -> None:
        def check_edit_planned_expense(
            result: screens.EditPlannedExpenseResult | None,
        ) -> None:
            match result:
                case None:
                    pass
                case screens.EditPlannedExpenseResult.OK:
                    self.query_one(widgets.PlannedExpenses).refresh_table()
                case _:
                    self.push_screen(screens.Error(result.value))

        row_id = self.query_one(widgets.PlannedExpenses).get_selected_row_id()
        assert isinstance(row_id, UUID)
        self.push_screen(
            screens.EditPlannedExpense(row_id=row_id), check_edit_planned_expense
        )

    def action_resolve_planned_expense_screen(self) -> None:
        def check_resolve_planned_expense(
            result: screens.ResolvePlannedExpenseResult | None,
        ) -> None:
            match result:
                case None:
                    pass
                case screens.ResolvePlannedExpenseResult.OK:
                    self.query_one(widgets.PlannedExpenses).refresh_table()
                case _:
                    self.push_screen(screens.Error(result.value))

        row_id = self.query_one(widgets.PlannedExpenses).get_selected_row_id()
        assert isinstance(row_id, UUID)
        self.push_screen(
            screens.ResolvePlannedExpense(row_id=row_id), check_resolve_planned_expense
        )

    def action_quit_screen(self) -> None:
        def check_quit(quit: bool | None) -> None:
            if quit:
                self.exit()

        self.push_screen(screens.Quit(), check_quit)


def main() -> None:
    Quackonomics().run()
