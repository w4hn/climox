from enum import Enum

from proxmoxer import ProxmoxAPI


class LXCStatus(Enum):
    RUNNING = "running"
    STOPPED = "stopped"


class PVENode:
    def __init__(
            self,
            name: str,
            containers: None | list["LXC"] = None,
            qemu: None | list["QEMU"] = None
            ) -> None:
        self.name = name
        self.containers = self._sort_vms(containers)
        self.qemu = self._sort_vms(qemu)

    def _sort_vms(self, vms: None | list) -> None | list:
        if vms:
            return sorted(vms)
        return vms

    def __repr__(self) -> str:
        print = f"node: {self.name}"
        print += "\n\t_______________________________"
        for container in self.containers:
            print += "\n\t" + container.__repr__()
        print += "\n\t_______________________________"
        for qemu in self.qemu:
            print += "\n\t" + qemu.__repr__()
        print += "\n\t_______________________________"
        return print


class LXC:
    def __init__(
            self,
            id: int,
            name: str,
            status: str,
            ip_address: None | str = None,
            ostype: None | str = None,
            tags: None | str = None,
            ) -> None:
        self.id = id
        self.name = name
        self.status: LXCStatus = self._get_status(status)
        self.ip_address = ip_address
        self.ostype = ostype
        self.tags = self._tags_to_list(tags)

    def _get_status(self, status: str) -> LXCStatus:
        match status:
            case "running":
                return LXCStatus.RUNNING
            case "stopped":
                return LXCStatus.STOPPED
            case _:
                raise ValueError("invalid lxc status")

    def _tags_to_list(self, tags) -> None | list[str]:
        if not tags or tags == " ":
            return None
        tags_list = tags.split(";")
        return tags_list

    def is_running(self) -> bool:
        return self.status == LXCStatus.RUNNING

    def __eq__(self, other) -> bool:
        if isinstance(other, LXC):
            return self.id == other.id
        if isinstance(other, str):
            return self.name == other
        return self.id == other

    def __lt__(self, other) -> bool:
        return self.id < other.id

    def __repr__(self) -> str:
        return f"{self.id}: {self.status.value} => {self.name} {self.ip_address}"


class QEMU:
    def __init__(
            self,
            id: int,
            name: str,
            status: str,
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


def get_cluster(proxmox: ProxmoxAPI) -> list[PVENode]:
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
            if new_container.status == LXCStatus.RUNNING: 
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
