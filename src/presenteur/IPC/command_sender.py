#######################################################################################################################
# Name:         Presenteur - IPC command sender
# Description:  IPC command sender for Presenteur - responsible for sending commands over TCP to the main instance
#######################################################################################################################

import argparse
import json
import socket
from typing import Any

from presenteur.config.config_structure import PresenteurConfig

import logging

logger = logging.getLogger(__name__)


def send_command(args: argparse.Namespace, config: PresenteurConfig) -> None:
    """ Send command to the main instance """

    sock = socket.socket()
    sock.connect((config.ipc_server.address, config.ipc_server.port))

    if args.toggle:
        logger.debug("[IPC] Sending overlay toggle command...")
        payload = {'set': 'toggle_overlay'}

    elif args.set:
        logger.debug(f"[IPC] Sending 'set' command {args.set}")

        item, value = args.set.split(':')

        payload = {'set': {'item': item, 'value': value}}

    elif args.get:
        logger.debug(f"[IPC] Sending 'get' command {args.get}")

        payload = {'get': {'item': args.get}}

    sock.send(json.dumps(payload).encode('utf-8'))

    response = sock.recv(4096).decode('utf-8')
    response = json.loads(response)

    logger.debug(f"[IPC] Response from main instance {response}")

    if args.get:
        logger.info(f"[IPC] Requested value is {response.get('value')}")

    sock.close()
