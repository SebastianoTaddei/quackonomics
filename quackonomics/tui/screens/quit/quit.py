from textual.app import ComposeResult
from textual.containers import Grid
from textual.screen import ModalScreen
from textual.widgets import Button, Label


class Quit(ModalScreen[bool]):
    CSS_PATH = "quit.tcss"

    BINDINGS = [("escape", "close")]

    def compose(self) -> ComposeResult:
        yield Grid(
            Label("Are you sure you want to quit?", id="question"),
            Button("Quit", variant="error", id="quit"),
            Button("Cancel", variant="primary", id="cancel"),
            id="dialog",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        match event.button.id:
            case "quit":
                self.dismiss(True)
            case _:
                self.dismiss(False)

    def action_close(self) -> None:
        self.dismiss(False)
