from enum import Enum

from proxmoxer import ProxmoxAPI


class LXCStatus(Enum):
    STOPPEND = "stopped"
    RUNNING = "running"


class PVENode:
    def __init__(
            self,
            name: str,
            containers: None | list["LXC"] = None,
            qemu: None | list["QEMU"] = None
            ) -> None:
        self.name = name
        self.containers = containers
        self.qemu = qemu

    def __repr__(self) -> str:
        print = f"node: {self.name}"
        print += "\n\t_______________________________"
        for container in sorted(self.containers):
            print += "\n\t" + container.__repr__()
        print += "\n\t_______________________________"
        for qemu in sorted(self.qemu):
            print += "\n\t" + qemu.__repr__()
        print += "\n\t_______________________________"
        return print


class LXC:
    def __init__(
            self,
            id: str,
            name: str,
            status: LXCStatus,
            ip_address: None | str = None,
            ostype: None | str = None,
            tags: None | str = None,
            ) -> None:
        self.id = id
        self.name = name
        self.status = status
        self.ip_address = ip_address
        self.ostype = ostype
        self.tags = self._tags_to_list(tags)

    def _tags_to_list(self, tags) -> None | list[str]:
        if not tags or tags == " ":
            return None
        tags_list = tags.split(";")
        return tags_list

    def is_running(self) -> bool:
        return self.status == "running"

    def __eq__(self, other) -> bool:
        if isinstance(other, LXC):
            return self.id == other.id
        if isinstance(other, str):
            return self.name == other
        return self.id == other

    def __lt__(self, other) -> bool:
        return self.id < other.id

    def __repr__(self) -> str:
        return f"{self.id}: {self.status} => {self.name} - {self.ip_address} | {self.tags}"


class QEMU:
    def __init__(
            self,
            id: str,
            name: str,
            status: LXCStatus
            ) -> None:
        self.id = id
        self.name = name
        self.status = status

    def __eq__(self, other) -> bool:
        if isinstance(other, LXC):
            return self.id == other.id
        return self.id == other

    def __lt__(self, other) -> bool:
        return self.id < other.id

    def __repr__(self) -> str:
        return f"{self.id}: {self.status} => {self.name}"


def get_pvenode(proxmox: ProxmoxAPI) -> list[PVENode]:
    nodes: list[PVENode] = []
    for pve_node in proxmox.nodes.get():
        lxc_containers: list[LXC] = []
        lxc_qemu: list[QEMU] = []
        for container in proxmox.nodes(pve_node["node"]).lxc.get():
            # TODO: check if new container without any tags works
            try:
                tags = container['tags']
            except KeyError:
                tags = None
            config = proxmox.nodes(pve_node["node"]).lxc(container["vmid"]).config.get()
            os = config["ostype"]
            new_container = LXC(
                    container['vmid'],
                    container['name'],
                    container['status'],
                    ostype=os,
                    tags=tags,
                    )
            if new_container.status == "running":
                interfaces = proxmox.nodes(pve_node["node"]).lxc(container["vmid"]).interfaces.get()
                new_container.ip_address = interfaces[1]["inet"].split("/")[0]

            lxc_containers.append(new_container)

        for qemu in proxmox.nodes(pve_node["node"]).qemu.get():
            new_qemu = QEMU(
                    qemu['vmid'],
                    qemu['name'],
                    qemu['status'],
                    )
            lxc_qemu.append(new_qemu)

        pve_node = PVENode(pve_node["node"], lxc_containers, lxc_qemu)
        nodes.append(pve_node)

    return nodes
