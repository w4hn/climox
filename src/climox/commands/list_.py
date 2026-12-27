import os
import typer
from rich import print
from proxmoxer import ProxmoxAPI
from ..nodes import PVENode, LXC, QEMU


app = typer.Typer()

proxmox = ProxmoxAPI(
        host="192.168.1.118",
        user="root@pam",
        # backend="ssh_paramiko",
        # sudo=True,
        password=os.environ.get("PROXMOX_PASSWORD"),
        verify_ssl=False
    )


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    """
    lists existing nodes and containers
    """
    if ctx.invoked_subcommand is None:
        node: list[PVENode] = get_pvenode(proxmox)
        print(node)


@app.command()
def container(pve_node: str, container_ids: list[int]) -> None:
    node: list[PVENode] = get_pvenode(proxmox)
    for container_id in container_ids:
        if container_id not in node.containers:
            raise ValueError("invalid container id")
        for container in node.containers:
            if container_id == container:
                print(container)


def get_pvenode(proxmox: ProxmoxAPI) -> PVENode:
    for pve_node in proxmox.nodes.get():
        lxc_containers: list[LXC] = []
        lxc_qemu: list[QEMU] = []
        for container in proxmox.nodes(pve_node["node"]).lxc.get():
            # TODO: check if container has "tags"
            # --> currently fails on new deployed containers as they don't
            # have the tags key yet
            new_container = LXC(
                    container['vmid'],
                    container['name'],
                    container['status'],
                    container['tags']
                    )
            lxc_containers.append(new_container)
        for qemu in proxmox.nodes(pve_node["node"]).qemu.get():
            new_qemu = QEMU(
                    qemu['vmid'],
                    qemu['name'],
                    qemu['status'],
                    )
            lxc_qemu.append(new_qemu)
        pve_node = PVENode(pve_node["node"], lxc_containers, lxc_qemu)
    return pve_node


if __name__ == "__main__":
    app()
