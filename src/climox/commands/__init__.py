import typer

from .list_ import app as list_app

app = typer.Typer()

app.add_typer(list_app)
