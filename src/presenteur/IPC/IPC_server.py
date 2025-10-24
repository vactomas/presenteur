#######################################################################################################################
# Name:         Presenteur - IPC server
# Description:  IPC server for presenteur - responsible for accepting commands over TCP
#######################################################################################################################

from __future__ import annotations
import threading
import socket
import json

from typing import TYPE_CHECKING, override

if TYPE_CHECKING:
    from presenteur.IPC.command_handler import CommandHandler
    from presenteur.config.config_structure import PresenteurConfig

import logging

logger = logging.getLogger(__name__)


class IPCServer(threading.Thread):
    """ Interprocess communication server class

    :method __init__: Initializes the object
    
    """

    def __init__(self, config: PresenteurConfig, handler: CommandHandler | None = None) -> None:
        """ Init 

        :param address: IP address on which the TCP socket will be exposed (defaults to 127.0.0.1)
        :param port:    Port on which the socket will be exposed (defaults to 24678)
        """
        super().__init__(daemon=True)

        self.enable: bool = True
        self.address: str = config.ipc_server.address
        self.port: int = config.ipc_server.port
        self.handler: CommandHandler | None = handler
        self.sock: socket.socket | None = None

    @override
    def run(self) -> None:
        """ Run the IPC server 

        :param self: Class instance
        """

        self.sock = socket.socket()
        self.sock.bind((self.address, self.port))
        self.sock.listen()

        logger.debug(f"[IPC] Server ready on {self.address}:{self.port}.")

        while self.enable:
            try:
                conn, addr = self.sock.accept()

                with conn:
                    data = conn.recv(4096).decode("utf-8").strip()

                    if not data:
                        continue

                    logger.debug(f"[IPC] Incoming data - {data}")

                    try:
                        payload = json.loads(data)
                    except json.JSONDecodeError:
                        logger.warning("[IPC] Incoming data was not encoded in JSON. Continuing...")
                        continue

                    if self.handler:
                        try:
                            logger.debug("[IPC] Executing command with command handler...")
                            response = self.handler.handle(payload)
                        except Exception as ex:
                            logger.critical(f"[IPC] Command handler failed with exception {ex}")
                            response = {'status': 'command_handler_failed'}
                    else:
                        response = {'status': 'no_handler'}

                    conn.sendall(json.dumps(response).encode('utf-8'))

            except OSError:
                logger.debug("[IPC] Socket closed.")
                break

    def stop(self) -> None:
        """ Stop the IPC server """

        self.enable = False

        if self.sock:
            self.sock.close()

        logger.debug("[IPC] Server stopped.")
