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
def main(
        ctx: typer.Context,
        exclude_ids: Annotated[None | list[int], typer.Option()] = None,
        ) -> None:
    """
    updates existing nodes and containers no command updates all running containers
    """
    if ctx.invoked_subcommand is not None:
        return
    test = proxmox.exec(id)
    print(test)


if __name__ == "__main__":
    app()
