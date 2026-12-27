import os
import typer
from proxmoxer import ProxmoxAPI
from ..nodes import PVENode, LXC, LXCStatus

app = typer.Typer(invoke_without_command=True)

proxmox = ProxmoxAPI(
        host="192.168.1.118",
        user="root@pam",
        password=os.environ.get("PROXMOX_PASSWORD"),
        verify_ssl=False
    )


@app.command()
def node(
        node: str,
        container_id: None | str = None
        ):
    pass


def get_pvenode(proxmox: ProxmoxAPI) -> PVENode:
    for pve_node in proxmox.nodes.get():
        lxc_containers: list[LXC] = []
        for container in proxmox.nodes(pve_node["node"]).lxc.get():
            new_container = LXC(
                    container['vmid'],
                    container['name'],
                    container['status']
                    )
            lxc_containers.append(new_container)
        pve_node = PVENode(pve_node["node"], lxc_containers)
    return pve_node


@app.callback()
def main():
    """
    lists existing nodes and containers
    """
    node = get_pvenode(proxmox)
    print(node)


if __name__ == "__main__":
    app()
