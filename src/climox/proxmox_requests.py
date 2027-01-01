from proxmoxer import ProxmoxAPI

from .nodes import LXC, QEMU, PVENode


def get_pve_node_names(proxmox: ProxmoxAPI) -> list[str]:
    node_names = []
    nodes = proxmox.nodes.get()
    for node in nodes:
        name = node["node"]
        node_names.append(name)
    return node_names


def get_pve_node(proxmox: ProxmoxAPI, node_name: str) -> PVENode:
    node_names = get_pve_node_names(proxmox)

    if node_name not in node_names:
        raise KeyError("invalid node name")

    pve_containers = []
    pve_qemus = []
    containers = proxmox.nodes(node_name).lxc.get()
    qemus = proxmox.nodes(node_name).qemu.get()

    for container in containers:
        new_container = get_container_info(proxmox, node_name, container)
        pve_containers.append(new_container)
    for qemu in qemus:
        new_qemu = get_qemu_info(proxmox, node_name, qemu)
        pve_qemus.append(new_qemu)

    return PVENode(node_name, pve_containers, pve_qemus)


def get_container_info(proxmox: ProxmoxAPI, node_name: str, container: dict) -> LXC:
    try:
        tags = container["tags"]
    except KeyError:
        tags = None

    new_container = LXC(container["vmid"], container["name"], container["status"], tags=tags)

    container_config = proxmox.nodes(node_name).lxc(new_container.id).config.get()
    new_container.ostype = container_config["ostype"]
    if new_container.is_running():
        interfaces = proxmox.nodes(node_name).lxc(new_container.id).interfaces.get()
        new_container.ip_address = interfaces[1]["inet"].split("/")[0]

    return new_container


def get_qemu_info(proxmox: ProxmoxAPI, node_name: str, qemu: dict) -> QEMU:
    new_qemu = QEMU(qemu["vmid"], qemu["name"], qemu["status"])
    return new_qemu


def get_cluster(proxmox: ProxmoxAPI) -> list[PVENode]:
    pve_nodes: list[PVENode] = []
    node_names = get_pve_node_names(proxmox)
    for node_name in node_names:
        pve_node = get_pve_node(proxmox, node_name)
        pve_nodes.append(pve_node)

    return pve_nodes
