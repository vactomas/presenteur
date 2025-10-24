#######################################################################################################################
# Name:         Presenteur - IPC
# Description:  Interprocess communication handler for the Presenteur app
#######################################################################################################################

__all__ = ["IPCServer", "CommandHandler", "check_for_running_instance", "send_command"]

from presenteur.IPC.IPC_server import IPCServer
from presenteur.IPC.command_handler import CommandHandler
from presenteur.IPC.instance_check import check_for_running_instance
from presenteur.IPC.command_sender import send_command
