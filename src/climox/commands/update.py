from typing import Annotated

import typer
from rich import print

from ..ssh_paramiko import SSHExecResponse, SSHSession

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
    prox = SSHSession("192.168.1.111", user="root")
    test: SSHExecResponse = prox.exec("echo hello")
    print(test)


if __name__ == "__main__":
    app()
