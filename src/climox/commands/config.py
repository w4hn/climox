import configparser
import os
from typing import Annotated

import typer
from dotenv import load_dotenv
from proxmoxer import AuthenticationError, ProxmoxAPI
from rich import print

app = typer.Typer()


climox_config = configparser.ConfigParser()
config_path = os.path.expanduser("~/.config/climox/")
config_file_path = os.path.join(config_path, "config")


@app.callback()
def main() -> None:
    """
    adjust the config of climox
    """


@app.command()
def create(
    default: Annotated[
        bool, typer.Option(help="overwrites the existing config with the default config")
    ] = False,
) -> None:
    create_config(default)


@app.command()
def change(
    host: Annotated[
        str | None, typer.Option("--host", "-h", help="changes the Proxmox host")
    ] = None,
    user: Annotated[
        str | None, typer.Option("--user", "-u", help="changes the Proxmox user")
    ] = None,
    use_ssh: Annotated[
        str | None,
        typer.Option(
            "--use_ssh",
            "-s",
            help="change to use ssh instead of https for cluster requests. Arguments are yes or no",
        ),
    ] = None,
) -> None:
    if not os.path.exists(config_file_path):
        create_config(False)
    change_config(host=host, user=user, use_ssh=use_ssh)


@app.command(name="list")
def list_() -> None:
    if not os.path.exists(config_file_path):
        create_config(False)
    with open(config_file_path) as configfile:
        config = configfile.read()
    print(config)


def create_config(overwrite: bool) -> None:
    climox_config["PROXMOX"] = {
        "Host": "192.168.1.1",
        "ProxmoxUser": "root@pam",
        "SshRequests": "no",
    }
    if not os.path.exists(config_path):
        os.mkdir(config_path)
    if overwrite:
        with open(config_file_path, "w") as configfile:
            climox_config.write(configfile)
    if os.path.exists(config_file_path):
        return
    with open(config_file_path, "x") as configfile:
        climox_config.write(configfile)


def read_config() -> dict:
    if not os.path.exists(config_file_path):
        create_config(False)
    climox_config.read(config_file_path)
    host = climox_config["PROXMOX"]["Host"]
    user = climox_config["PROXMOX"]["ProxmoxUser"]
    use_ssh = climox_config["PROXMOX"].getboolean("SshRequests")
    config_data = {"host": host, "user": user, "use_ssh": use_ssh}
    return config_data


def login(password: None | str) -> ProxmoxAPI:
    config_data = read_config()
    if config_data["use_ssh"]:
        try:
            return ProxmoxAPI(host=config_data["host"], user="root", backend="ssh_paramiko")
        except AuthenticationError:
            raise ValueError("invalid login data")
    try:
        return ProxmoxAPI(
            host=config_data["host"], user=config_data["user"], password=password, verify_ssl=False
        )
    except AuthenticationError:
        raise ValueError("invalid login data")


def get_password(dev: bool, config: dict) -> str | None:
    if dev:
        load_dotenv()
        return os.environ.get("PROXMOX_PASSWORD")
    elif config["use_ssh"]:
        return None
    else:
        return typer.prompt("password", hide_input=True)


def change_config(
    host: str | None = None, user: str | None = None, use_ssh: bool | None = None
) -> None:
    climox_config.read(config_file_path)
    if host is not None:
        climox_config["PROXMOX"]["Host"] = host
    if user is not None:
        climox_config["PROXMOX"]["ProxmoxUser"] = user
    if use_ssh is not None and use_ssh == "yes" or use_ssh == "no":
        climox_config["PROXMOX"]["SshRequests"] = use_ssh

    with open(config_file_path, "w") as configfile:
        climox_config.write(configfile)


if __name__ == "__main__":
    app()
