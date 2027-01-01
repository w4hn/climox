from typing import Annotated

import typer
from rich import print

from ..nodes import LXC, PVENode
from ..proxmox_requests import get_cluster, get_pve_node_names
from ..ssh_paramiko import SSHExecResponse, SSHSession
from .config import get_password, login, read_config

app = typer.Typer(no_args_is_help=True)


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    password: Annotated[str | None, typer.Option(envvar="PROXMOX_PASSWORD", hidden=True)] = None,
    dev: Annotated[bool, typer.Option("--dev", "-d", hidden=True)] = False,
) -> None:
    """
    updates existing nodes and containers
    """
    if ctx.invoked_subcommand:
        config = read_config()
        password = get_password(dev, config)
        global proxmox
        proxmox = login(password)


@app.command()
def all(
    verbose: Annotated[bool, typer.Option("--verbose", "-d", help="Show console output")] = False,
) -> None:
    """
    updates all containers
    """
    nodes = get_cluster(proxmox)

    for node in nodes:
        update_node(node, verbose)


@app.command(no_args_is_help=True)
def container(
    node: Annotated[str, typer.Argument()],
    ids: Annotated[list[int], typer.Argument()],
    verbose: Annotated[bool, typer.Option("--verbose", "-d", help="Show console output")] = False,
) -> None:
    """
    updates a container of a node by container id
    """
    nodes = get_cluster(proxmox)
    relevant_node: None | PVENode = None
    for pve_node in nodes:
        if pve_node.name == node:
            relevant_node = pve_node
    if not relevant_node:
        raise ValueError("invalid node")

    for container_id in ids:
        if container_id not in relevant_node.containers:
            print("invalid container")
        for container in relevant_node.containers:
            if container.id != container_id:
                continue
            update_container(container, verbose)


@app.command()
def node(
    node: Annotated[str, typer.Argument()],
    verbose: Annotated[bool, typer.Option("--verbose", "-d", help="Show console output")] = False,
) -> None:
    """
    updates all containers in a node
    """
    nodes = get_cluster(proxmox)
    node_names = get_pve_node_names(proxmox)
    if node not in node_names:
        print("invalid node")
    for pve_node in nodes:
        if pve_node.name != node:
            continue
        update_node(pve_node, verbose)


def update_node(node: PVENode, verbose: bool) -> None:
    for container in node.containers:
        if not container.is_running():
            continue
        update_container(container, verbose)


def update_container(container: LXC, verbose: bool) -> None:
    if not container.is_running():
        print(f"{container.id}-{container.name}: container is not running\n")
        return
    print(f"{container.id}-{container.name}: updating container")
    prox = establish_ssh_connection(container)
    response = update_container_os(prox, container)
    prox.close()
    if verbose:
        print(response)
    print(f"{container.id}-{container.name}: updated\n")


def establish_ssh_connection(container: LXC) -> SSHSession:
    try:
        return SSHSession(container.ip_address)
    except ConnectionError as exc:
        raise RuntimeError(f"Failed to connect to host {container.id}-{container.name}") from exc


def update_container_os(ssh_session: SSHSession, container: LXC) -> SSHExecResponse | str:
    match container.ostype:
        case "debian":
            return ssh_session.exec("apt update && apt upgrade -y")
        case "ubuntu":
            return ssh_session.exec("apt update && apt upgrade -y")
        case "archlinux":
            return ssh_session.exec("pacman --no-confirm -Syu")
        case "fedora":
            return ssh_session.exec("dnf upgrade --refresh -y")
        case _:
            return f"update not implemented for {container.ostype}"


if __name__ == "__main__":
    app()
