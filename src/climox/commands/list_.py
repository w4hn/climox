import typer
from rich import print
from typing import Annotated
from .config import proxmox
from ..nodes import PVENode, LXC, QEMU, get_pvenode


app = typer.Typer()


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    """
    lists existing nodes and containers
    """
    if ctx.invoked_subcommand is not None:
        return

    node: list[PVENode] = get_pvenode(proxmox)
    print(node)


@app.command()
def container(
        pve_node: Annotated[str, typer.Argument()],
        ids: Annotated[None | list[int], typer.Argument()] = None,
        name: Annotated[str, typer.Option()] = "",
        ) -> None:
    # i hate everything here
    # maybe change to handle the arguments in the function
    # instead of with --name and ids
    node: list[PVENode] = get_pvenode(proxmox)
    if ids is None:
        if name in node.containers:
            for container in node.containers:
                if name == container:
                    print(container)
                    return
        else:
            raise ValueError("invaild container name")

    for container_id in ids:
        if container_id not in node.containers:
            raise ValueError("invalid container id")
        for container in node.containers:
            if container_id == container:
                print(container)


if __name__ == "__main__":
    app()
