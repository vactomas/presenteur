#######################################################################################################################
# Name:         Presenteur - IPC command handler
# Description:  IPC command handler for presenteur - responsible for accepting commands over TCP
#######################################################################################################################

from __future__ import annotations
from typing import TYPE_CHECKING

from presenteur.config import config_write

if TYPE_CHECKING:
    from presenteur.app import Presenteur

import logging

logger = logging.getLogger(__name__)

import gi

gi.require_version("GLib", "2.0")
from gi.repository import GLib

from typing import Any


def _convert_value(value: Any, field_type: type) -> Any:
    """ Convert value from command to fields type

    :param value: any value provided by the IPC JSON API
    :param field_type: config field type
    """
    if isinstance(value, field_type):
        return value
    if field_type is bool:
        if "true" in value or "True" in value:
            value = True
        elif "false" in value or "False" in value:
            value = False
        else:
            raise ValueError
        return value
    if field_type is int:
        return int(value)
    if field_type is float:
        return float(value)
    return str(value)


class CommandHandler():
    """ Command handler for the IPC 

    :method handle: performs necessary steps defined by the command
    """

    def __init__(self, app: Presenteur) -> None:
        """ Initiate the command handler 
    
        :param overlay: PresenteurOverlay class instance
        """

        self.app: Presenteur = app

    def handle(self, payload: dict[str, Any]) -> dict[str, Any]:
        """ Command handler for the IPC 

        :param self: CommandHandler class instance - self
        :param payload: dictionary containing the payload from the IPC client
        """

        if payload.get('set') is not None:

            if payload['set'] == 'toggle_overlay':
                logger.debug(f"[IPC] Overlay visibility: {self.app.overlay.get_visible()}")

                if self.app.overlay.get_visible():
                    GLib.idle_add(self.app.overlay.hide, priority=GLib.PRIORITY_HIGH_IDLE)
                    ret_payload = {'status': 'overlay_hidden'}
                else:
                    GLib.idle_add(self.app.overlay.show, priority=GLib.PRIORITY_HIGH_IDLE)
                    ret_payload = {'status': 'overlay_shown'}

            else:
                logger.debug(f"[IPC] Set command {payload['set']}")

                item_path = payload['set']['item'].split('.')
                value = payload['set']['value']

                config = self.app.config

                for item in item_path[:-1]:
                    if hasattr(config, item):
                        config = getattr(config, item)
                    else:
                        logger.warning(f"[IPC] Couldn't find key {item} in the config structure")
                        ret_payload = {'status': 'invalid_config_key'}

                item_key = item_path[-1]
                field_type = type(getattr(config, item_key))
                new_value = _convert_value(value, field_type)
                setattr(config, item_key, new_value)

                logger.debug(f"[IPC] Updated {payload['set']['item']} to {new_value}")

                config_write(self.app.config_file_path, self.app.config)

                ret_payload = {'status': 'change_success'}

        elif payload.get('get') is not None:
            logger.debug(f"[IPC] Get command {payload['get']}")

            item_path = payload['get']['item'].split('.')

            config = self.app.config

            for item in item_path:
                if hasattr(config, item):
                    config = getattr(config, item)
                else:
                    logger.warning(f"[IPC] Couldn't find key {item} in the config structure")
                    ret_payload = {'status': 'invalid_config_key'}

            logging.debug(f"{config}, {type(config)}")

            ret_payload = {'status': 'complete', 'value': config}

        else:
            logger.debug("[IPC] Invalid command")
            ret_payload = {'status': 'invalid_command'}

        return ret_payload
