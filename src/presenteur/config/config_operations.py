#######################################################################################################################
# Name:         Presenteur - yaml config operations
# Description:  YAML config file import and write
#######################################################################################################################

from presenteur.config.config_structure import *
from ruamel.yaml import YAML
from pathlib import Path
from importlib import resources
import shutil

import logging

logger = logging.getLogger(__name__)


def config_import(config_file_path: Path) -> PresenteurConfig:
    """ YAML config file importer 

    :param config_file_path: Path to the config file
    :return: PresenteurConfig class instance
    """

    logger.debug(f"[CONFIG] Importing configuration from file {config_file_path}.")

    if not config_file_path.exists():
        logger.debug(f"[CONFIG] User config file doesn't exist. Copying default configuration...")
        with resources.as_file(
            resources.files(__package__).joinpath('default_config.yaml')
        ) as path:
            shutil.copy(path, config_file_path)

    yaml = YAML()

    with open(config_file_path, 'r') as f:
        conf = yaml.load(f)

    overlay_config = OverlayConfig(conf['overlay']['monitor_id'])

    spotlight_config = SpotlightConfig(
        conf['spotlight']['enable'], conf['spotlight']['radius'], conf['spotlight']['ring_enable'],
        conf['spotlight']['ring_thickness'], conf['spotlight']['ring_colour']
    )

    laserdot_config = LaserDotConfig(
        conf['laserdot']['enable'], conf['laserdot']['radius'], conf['laserdot']['colour']
    )

    ipc_server_config = IPCServerConfig(conf['ipc_server']['address'], conf['ipc_server']['port'])

    logger.debug(f"[CONFIG] Configuration import complete.")

    return PresenteurConfig(overlay_config, spotlight_config, laserdot_config, ipc_server_config)


def config_write(config_file_path: Path, active_config: PresenteurConfig) -> None:
    """ YAML config export

    :param config_file_path: Path to the config file
    :param active_config: PresenteurConfig class instance
    """

    yaml = YAML()

    with open(config_file_path, 'r') as f:
        config = yaml.load(f)

    # Change overlay settings according to user input
    config['overlay']['monitor_id'] = active_config.overlay.monitor_id

    # Change spotlight settings according to user input
    config['spotlight']['enable'] = active_config.spotlight.enable
    config['spotlight']['radius'] = active_config.spotlight.radius
    config['spotlight']['ring_enable'] = active_config.spotlight.ring_enable
    config['spotlight']['ring_thickness'] = active_config.spotlight.ring_thickness
    config['spotlight']['ring_colour'] = active_config.spotlight.ring_colour

    # Change laserdot settings according to user input
    config['laserdot']['enable'] = active_config.laserdot.enable
    config['laserdot']['radius'] = active_config.laserdot.radius
    config['laserdot']['colour'] = active_config.laserdot.colour

    # Change IPC server settings according to user input
    config['ipc_server']['address'] = active_config.ipc_server.address
    config['ipc_server']['port'] = active_config.ipc_server.port

    with open(config_file_path, 'w') as f:
        yaml.dump(config, f)
