import typer

from .commands.list_ import app as list_app
from .commands.update import app as update_app
from .commands.config import app as config_app


app = typer.Typer(no_args_is_help=True)
app.add_typer(list_app, name="list")
app.add_typer(update_app, name="update")
app.add_typer(config_app, name="config")


@app.callback()
def main():
    """
    A cli tool to update your Proxmox containers
    """


if __name__ == "__main__":
    app()
