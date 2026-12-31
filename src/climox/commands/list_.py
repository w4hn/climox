from typing import Annotated

import typer
from rich import print

from ..nodes import PVENode
from ..proxmox_requests import get_cluster, get_pve_node, get_pve_node_names
from .config import proxmox

app = typer.Typer()


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    """
    lists existing nodes and containers
    """
    if ctx.invoked_subcommand is not None:
        return

    nodes: list[PVENode] = get_cluster(proxmox)
    for node in nodes:
        print(node)


@app.command()
def nodes() -> None:
    node_names = get_pve_node_names(proxmox)
    for node_name in node_names:
        print(node_name)


@app.command()
def node(node_name: Annotated[str, typer.Argument()]) -> None:
    node = get_pve_node(proxmox, node_name)
    print(node)


@app.command()
def container(
    pve_node: Annotated[str, typer.Argument()],
    ids: Annotated[None | list[int], typer.Argument()] = None,
    name: Annotated[str, typer.Option()] = "",
) -> None:
    node = get_pve_node(proxmox, pve_node)
    if ids is None:
        if name in node.containers:
            for container in node.containers:
                if name == container.name:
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
