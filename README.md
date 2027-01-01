# climox

> [!warning]
> climox is a learning project. Use it at your own responsibilty.

climox is a cli tool to update or list or execute commands remotly.
It gets your cluster informations via the REST API with [Proxmoxer](https://proxmoxer.github.io/docs/latest/) and executes commands in the containers via [ssh](https://www.paramiko.org/).

## Install

> [!note]
> climox currently needs a preconfigured ssh agent with an ssh config to work.

climox is still in development.
If you want to try it you will need to have [uv installed](https://docs.astral.sh/uv/getting-started/installation/).
Start by cloning this repository:

```
git clone https://github.com/w4hn/climox.git
```

change "host" and "user" in src/climox/commands/config.py.
You also need to add your password for the node login in the .env file.

## Usage

It is easyiest to run climox in the virtual environment.
You can start by running the following commands in the cloned directory:

```
uv sync
source .venv/bin/activate
```

for further informations read the [uv documentation](https://docs.astral.sh/uv/pip/environments/).
Afterwards climox can be used with it's name.

#### Initial configuration

climox will create a config file in ~/.config/climox/ witch you need to adjust to your needs. You can either do it directly in the file or via the cli:

```
climox config change --host "ip-of-your-proxmox-node"
```

changes the ip on which climox makes its api calls.
to show your current config you can simply type:

```
climox config list
```

Use_ssh is the option to make api calls via ssh. It is however not recommended as it is really slow.

#### Examples

Show basic help to get the commands:

```
climox --help
```

List all nodes, containers and qemus:

```
climox list all
```

Update all nodes, containers and qemus:

```
climox update all
```

Update container 110 of node "pve"

```
climox update container pve 110
```
