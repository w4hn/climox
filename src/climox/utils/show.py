from proxmoxer import ProxmoxAPI


def list_containers(proxmox: ProxmoxAPI):
    for pve_node in proxmox.nodes.get():
        print("{0}:" .format(pve_node['node']))
        for container in proxmox.nodes(pve_node['node']).lxc.get():
            print("\t{0}. {1} => {2}".format(container['vmid'], container['name'], container['status']))
