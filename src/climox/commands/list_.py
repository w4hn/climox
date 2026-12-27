import os
import typer
from proxmoxer import ProxmoxAPI
from ..nodes import PVENode, LXC, QEMU


app = typer.Typer(invoke_without_command=True)

proxmox = ProxmoxAPI(
        host="192.168.1.118",
        user="root@pam",
        # backend="ssh_paramiko",
        # sudo=True,
        password=os.environ.get("PROXMOX_PASSWORD"),
        verify_ssl=False
    )


@app.callback()
def main():
    """
    lists existing nodes and containers
    """
    node: list[PVENode] = get_pvenode(proxmox)
    print(node)


@app.command()
def container(
        pve_node: str,
        container_id: None | str,
        ):
    node: list[PVENode] = get_pvenode(proxmox)
    if container_id not in node.containers:
        raise ValueError("invalid container id")
    return print(node.containers.container_id)



def get_pvenode(proxmox: ProxmoxAPI) -> PVENode:
    for pve_node in proxmox.nodes.get():
        lxc_containers: list[LXC] = []
        lxc_qemu: list[QEMU] = []
        for container in proxmox.nodes(pve_node["node"]).lxc.get():
            new_container = LXC(
                    container['vmid'],
                    container['name'],
                    container['status'],
                    #container['tags']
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
