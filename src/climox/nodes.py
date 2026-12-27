from enum import Enum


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
            tags: None | str = None,
            ) -> None:
        self.id = id
        self.name = name
        self.status = status
        self.tags = tags

    def __eq__(self, other) -> bool:
        if isinstance(other, LXC):
            return self.id == other.id
        return self.id == other

    def __lt__(self, other) -> bool:
        return self.id < other.id

    def __repr__(self) -> str:
        return f"{self.id}: {self.name} => {self.status}"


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
        return f"{self.id}: {self.name} => {self.status}"
