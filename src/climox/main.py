import typer

from .commands.list_ import app as list_app


app = typer.Typer(no_args_is_help=True)
app.add_typer(list_app, name="list")


@app.callback()
def main():
    """
    A cli tool to update your Proxmox containers
    """


if __name__ == "__main__":
    app()
