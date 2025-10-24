#######################################################################################################################
# Name:         Presenteur - Instance check
# Description:  Function to check if another instance is running
#######################################################################################################################

from __future__ import annotations
import socket
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from presenteur.config.config_structure import PresenteurConfig

import logging

logger = logging.getLogger(__name__)


def check_for_running_instance(config: PresenteurConfig) -> bool:
    """ Check for another running instance 

    :param config: App config
    """
    sock = socket.socket()
    sock.settimeout(0.5)

    try:
        sock.connect((config.ipc_server.address, config.ipc_server.port))
        sock.close()
        return True

    except (ConnectionRefusedError, OSError, socket.timeout) as ex:
        sock.close()
        return False
