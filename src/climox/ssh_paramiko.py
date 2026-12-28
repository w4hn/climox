import os

import paramiko


class SSHExecResponse:
    def __init__(
            self,
            stdout: str,
            stderr: str,
            exit_status: int
            ) -> None:
        self.stdout = stdout
        self.stderr = stderr
        self.exit_status = exit_status

    def __repr__(self):
        display = ""
        if self.stdout:
            display += self.stdout + "\n"
        if self.stderr != "":
            display += self.stderr + "\n"
        if self.exit_status == 0:
            display += "Success"
        else:
            display += "Failed"

        return display


class SSHSession:
    def __init__(
            self,
            host: str,
            user: str,
            password: None | str = None,
            private_key_file: None | str = None,
            timeout: int = 5,
            port: int = 22
            ) -> None:
        self.host = host
        self.user = user
        self.password = password
        self.private_key_file = private_key_file
        self.timeout = timeout
        self.port = port

        self.ssh_client = self._connect()

    def _connect(self):
        ssh_client = paramiko.SSHClient()
        ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        if self.private_key_file:
            key_filename = os.path.expanduser(self.private_key_file)
        else:
            key_filename = None

        ssh_client.connect(
            self.host,
            username=self.user,
            allow_agent=(not self.password),
            look_for_keys=True,
            key_filename=key_filename,
            password=self.password,
            timeout=self.timeout,
            port=self.port,
        )

        return ssh_client

    def exec(self, command) -> SSHExecResponse:
        session = self.ssh_client.get_transport().open_session()
        session.exec_command(command)
        stdout = session.makefile("rb", -1).read().decode()
        stderr = session.makefile_stderr("rb", -1).read().decode()
        exit_status = session.recv_exit_status()
        session.close()
        return SSHExecResponse(stdout, stderr, exit_status)

    def close(self) -> None:
        return self.ssh_client.close()
