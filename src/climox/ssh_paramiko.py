import os

import paramiko


class SSHExecResponse:
    def __init__(self, stdout: str, stderr: str, exit_status: int) -> None:
        self.stdout = stdout
        self.stderr = stderr
        self.exit_status = exit_status

    def __repr__(self):
        display = ""
        if self.exit_status == 0:
            display += self.stdout
        else:
            display += "Failed:"
            display += self.stderr

        return display


class SSHSession:
    def __init__(
        self,
        host: str,
        user: None | str = "root",
        password: None | str = None,
        private_key_file: None | str = None,
        timeout: int = 5,
        port: int = 22,
    ) -> None:
        self.host = host
        self.user = user
        self.password = password
        self.private_key_file = private_key_file
        self.timeout = timeout
        self.port = port

        self.config: None | paramiko.SSHConfig = self._get_config()
        self.pkey: None | str = self._get_pkey_from_agent()
        self.ssh_client = self._connect()

    def _get_config(self) -> paramiko.SSHConfig:
        try:
            ssh_config_path = os.path.expanduser("~/.ssh/config")
            return paramiko.SSHConfig.from_path(ssh_config_path)
        except FileNotFoundError:
            raise FileNotFoundError("no ssh config found")

    def _get_pkey_from_agent(self) -> None:
        host = self.config.lookup(self.host)
        pubfile = os.path.expanduser(host["identityfile"][0])
        with open(pubfile, "r") as f:
            pubkey = f.read().split()[1]

        agent = paramiko.Agent()
        pkey = None
        for key in agent.get_keys():
            if key.get_base64() == pubkey:
                pkey = key
                break
        return pkey

    def _connect(self) -> paramiko.SSHClient:
        ssh_client = paramiko.SSHClient()
        ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        if self.private_key_file:
            key_filename = os.path.expanduser(self.private_key_file)
        else:
            key_filename = None

        ssh_client.connect(
            self.host,
            username=self.user,
            allow_agent=(not self.password and not self.pkey),
            look_for_keys=(not self.pkey),
            key_filename=key_filename,
            pkey=self.pkey,
            password=self.password,
            timeout=self.timeout,
            port=self.port,
        )

        return ssh_client

    def exec(self, command) -> SSHExecResponse:
        """
        executes a shell command
        """
        session = self.ssh_client.get_transport().open_session()
        session.exec_command(command)
        stdout = session.makefile("rb", -1).read().decode()
        stderr = session.makefile_stderr("rb", -1).read().decode()
        exit_status = session.recv_exit_status()
        session.close()
        return SSHExecResponse(stdout, stderr, exit_status)

    def close(self) -> None:
        return self.ssh_client.close()
