from typing import Annotated

import typer
from rich import print

from ..nodes import LXC, PVENode, get_cluster
from ..ssh_paramiko import SSHExecResponse, SSHSession
from .config import proxmox

app = typer.Typer(no_args_is_help=True)


@app.command()
def container(
        node: Annotated[str, typer.Argument()],
        ids: Annotated[list[int], typer.Argument()],
        verbose: Annotated[bool, typer.Option(help="Show console output")] = False,
        ) -> None:
    """
    updates a container of a pve node by container id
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
            if container.id == container_id:
                if not container.is_running():
                    print(f"{container.id}-{container.name}: container is not running\n")
                    continue
                print(f"{container.id}-{container.name}: updating container")
                prox = establish_ssh_connection(container)
                response = update_container(prox, container)
                prox.close()
                if verbose:
                    print(response)
                print(f"{container.id}-{container.name}: updated\n")


@app.callback(invoke_without_command=True)
def main() -> None:
    """
    updates existing nodes and containers no command updates all running containers
    """


@app.command()
def all(
        exclude_ids: Annotated[None | list[int], typer.Option()] = None,
        verbose: Annotated[bool, typer.Option(help="Show console output")] = False,
        ) -> None:
    """
    updates all containers
    """
    nodes = get_cluster(proxmox)

    for node in nodes:
        for container in node.containers:
            if not container.ip_address:
                continue
            print(f"{container.id}-{container.name}: updating container")
            prox = establish_ssh_connection(container)
            response = update_container(prox, container)
            prox.close()
            if verbose:
                print(response)
            print(f"{container.id}-{container.name}: updated\n")


def establish_ssh_connection(container: LXC) -> SSHSession:
    try:
        return SSHSession(container.ip_address)
    except ConnectionError as exc:
        raise RuntimeError(f"Failed to connect to host {container.id}-{container.name}") from exc


def update_container(ssh_session: SSHSession, container: LXC) -> SSHExecResponse | str:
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
