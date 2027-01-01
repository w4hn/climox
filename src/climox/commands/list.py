from typing import Annotated

import typer
from rich import print

from ..nodes import PVENode
from ..proxmox_requests import get_cluster, get_pve_node, get_pve_node_names
from .config import get_password, login, read_config

app = typer.Typer()


@app.callback(no_args_is_help=True)
def main(
    ctx: typer.Context,
    password: Annotated[str | None, typer.Option(envvar="PROXMOX_PASSWORD", hidden=True)] = None,
    dev: Annotated[bool, typer.Option("--dev", "-d", hidden=True)] = False,
) -> None:
    """
    lists existing nodes, containers and qemus
    """
    if ctx.invoked_subcommand:
        config = read_config()
        password = get_password(dev, config)
        global proxmox
        proxmox = login(password)


@app.command()
def all() -> None:
    """
    lists nodes, containers and qemus in the Proxmox cluster
    """
    nodes: list[PVENode] = get_cluster(proxmox)
    for node in nodes:
        print(node)


@app.command()
def nodes() -> None:
    """
    lists nodes in cluster
    """
    node_names = get_pve_node_names(proxmox)
    for node_name in node_names:
        print(node_name)


@app.command(no_args_is_help=True)
def node(
    node_name: Annotated[str, typer.Argument()],
) -> None:
    """
    lists a specific node
    """
    node = get_pve_node(proxmox, node_name)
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
