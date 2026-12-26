import typer
import os
from .utils.show import list_containers
from proxmoxer import ProxmoxAPI

app = typer.Typer()

proxmox = ProxmoxAPI(
        host="192.168.1.118",
        user="root@pam",
        password=os.environ.get("PROXMOX_PASSWORD"),
        verify_ssl=False
    )


@app.command()
def update():
    pass


@app.command()
def show():
    list_containers(proxmox)
