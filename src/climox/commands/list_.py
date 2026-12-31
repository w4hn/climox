from typing import Annotated

import typer
from rich import print

from ..nodes import PVENode
from ..proxmox_requests import get_cluster, get_pve_node, get_pve_node_names

app = typer.Typer()


@app.callback(no_args_is_help=True)
def main():
    """
    lists existing nodes, containers and qemus
    """


@app.command()
def all() -> None:
    """
    lists a nodes, containers and qemus in the Proxmox cluster
    """
    nodes: list[PVENode] = get_cluster()
    for node in nodes:
        print(node)


@app.command()
def nodes() -> None:
    """
    lists nodes in cluster
    """
    node_names = get_pve_node_names()
    for node_name in node_names:
        print(node_name)


@app.command(no_args_is_help=True)
def node(node_name: Annotated[str, typer.Argument()]) -> None:
    """
    lists a specific node
    """
    node = get_pve_node(node_name)
    print(node)


@app.command(no_args_is_help=True)
def container(
    pve_node: Annotated[str, typer.Argument()],
    ids: Annotated[None | list[int], typer.Argument()] = None,
    name: Annotated[str, typer.Option()] = "",
) -> None:
    """
    lists a specific container from a node
    """
    node = get_pve_node(pve_node)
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
