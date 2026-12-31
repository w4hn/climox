from enum import Enum


class LXCStatus(Enum):
    RUNNING = "running"
    STOPPED = "stopped"


class PVENode:
    def __init__(
        self,
        name: str,
        containers: None | list["LXC"] = None,
        qemus: None | list["QEMU"] = None,
    ) -> None:
        self.name = name
        self.containers = self._sort_vms(containers)
        self.qemus = self._sort_vms(qemus)

    def _sort_vms(self, vms: None | list) -> None | list:
        if vms:
            return sorted(vms)
        return vms

    def __repr__(self) -> str:
        print = f"node: {self.name}"
        print += "\n\t_______________________________"
        if self.containers != None:
            for container in self.containers:
                print += "\n\t" + container.__repr__()
        print += "\n\t_______________________________"
        if self.qemus != None:
            for qemu in self.qemus:
                print += "\n\t" + qemu.__repr__()
        print += "\n\t_______________________________"
        return print


class VM:
    def __init__(self, id: int, name: str, status: str) -> None:
        self.id = id
        self.name = name
        self.status = self._get_status(status)

    def _get_status(self, status: str) -> LXCStatus:
        match status:
            case "running":
                return LXCStatus.RUNNING
            case "stopped":
                return LXCStatus.STOPPED
            case _:
                raise ValueError("invalid lxc status")

    def is_running(self) -> bool:
        return self.status == LXCStatus.RUNNING

    def __eq__(self, other) -> bool:
        if isinstance(other, VM):
            return self.id == other.id
        if isinstance(other, str):
            return self.name == other
        return self.id == other

    def __lt__(self, other) -> bool:
        return self.id < other.id

    def __gt__(self, other) -> bool:
        return self.id > other.id

    def __repr__(self) -> str:
        return f"{self.id}: {self.status.value} => {self.name}"


class LXC(VM):
    def __init__(
        self,
        id: int,
        name: str,
        status: str,
        ip_address: None | str = None,
        ostype: None | str = None,
        tags: None | str = None,
    ) -> None:
        super().__init__(id, name, status)
        self.ip_address = ip_address
        self.ostype = ostype
        self.tags = self._tags_to_list(tags)

    def _tags_to_list(self, tags) -> None | list[str]:
        if not tags or tags == " ":
            return None
        tags_list = tags.split(";")
        return tags_list


class QEMU(VM):
    def __init__(self, id: int, name: str, status: str) -> None:
        super().__init__(id, name, status)
