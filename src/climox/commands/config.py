import os

import typer
from dotenv import load_dotenv
from proxmoxer import ProxmoxAPI

app = typer.Typer()

load_dotenv()

proxmox = ProxmoxAPI(
        host="192.168.1.118",
        user="root@pam",
        #backend="ssh_paramiko",
        # sudo=True,
        password=os.environ.get("PROXMOX_PASSWORD"),
        verify_ssl=False
    )

ssh_user = None


@app.callback()
def main():
    """
    adjust the config of climox
    """


if __name__ == "__main__":
    app()
