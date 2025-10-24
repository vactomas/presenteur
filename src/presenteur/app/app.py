#######################################################################################################################
# Name:         Presenteur - app
# Description:  Projecteur like app, which allows users to use the Logitech Spotlight device on Linux
#######################################################################################################################

from pathlib import Path
from presenteur.config import PresenteurConfig
from presenteur.overlay import PresenteurOverlay
from presenteur.IPC import IPCServer, CommandHandler

import gi

gi.require_version('Gtk', '4.0')
from gi.repository import Gtk

import signal

import logging

logger = logging.getLogger(__name__)


class Presenteur(Gtk.Application):
    """ Main app class """

    def __init__(self, config: PresenteurConfig, config_file_path: Path) -> None:
        logger.info("[APP] Starting Presenteur...")

        super().__init__(application_id='com.Presenteur.presenteur')

        self.config: PresenteurConfig = config
        self.config_file_path: Path = config_file_path
        self.overlay: PresenteurOverlay = PresenteurOverlay(self.config)
        self.command_handler: CommandHandler = CommandHandler(app=self)
        self.ipc_server: IPCServer = IPCServer(handler=self.command_handler, config=self.config)

        self.ipc_server.start()

        signal.signal(signal.SIGINT, self.signal_handler)

        logger.debug("[APP] Initialization complete.")

    def do_activate(self) -> None:
        self.overlay.set_application(self)

    def on_window_close(self, window) -> bool:
        """ Handle window close """
        self.shutdown()
        return False

    def signal_handler(self, sig, frame) -> None:
        """ Handle CTRL+C command """
        self.shutdown()

    def shutdown(self) -> None:
        """ Shutdown app """
        logger.info("[APP] Shutting down...")
        self.ipc_server.stop()
        self.quit()
