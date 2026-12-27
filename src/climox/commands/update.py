import typer
import os
from rich import print
from typing import Annotated
from .config import proxmox
from ..nodes import PVENode, LXC, QEMU


app = typer.Typer()


def container(
        node: Annotated[str, typer.Argument()],
        ids: Annotated[list[int], typer.Argument()],
        ) -> None:
    pass


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    """
    updates existing nodes and containers
    """
    if ctx.invoked_subcommand is None:
        pass


if __name__ == "__main__":
    app()
