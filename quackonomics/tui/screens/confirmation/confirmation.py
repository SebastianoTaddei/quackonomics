from textual.app import ComposeResult
from textual.containers import Grid
from textual.screen import ModalScreen
from textual.widgets import Button, Label


class Confirmation(ModalScreen[bool]):
    CSS_PATH = "confirmation.tcss"

    BINDINGS = [("escape", "close")]

    message: str

    def __init__(self, message: str) -> None:
        super().__init__()

        self.message = message

    def compose(self) -> ComposeResult:
        yield Grid(
            Label(self.message, id="message"),
            Button("Ok", variant="primary", id="ok"),
            Button("Cancel", id="cancel"),
            id="dialog",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        match event.button.id:
            case "ok":
                self.dismiss(True)
            case _:
                self.dismiss(False)

    def action_close(self) -> None:
        self.dismiss(False)
