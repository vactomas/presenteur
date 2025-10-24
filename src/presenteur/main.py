#######################################################################################################################
# Name:         Presenteur
# Description:  Projecteur like app, which allows users to use the Logitech Spotlight device on Linux
#######################################################################################################################

from presenteur.app import Presenteur
from presenteur.IPC import check_for_running_instance, send_command
from presenteur.config import config_import

import argparse
from platformdirs import user_config_dir, user_log_dir
from pathlib import Path
import sys
import logging
import datetime as dt

APP_NAME = "Presenteur"

config_path = Path(user_config_dir(APP_NAME))
log_path = Path(user_log_dir(APP_NAME))
config_path.mkdir(parents=True, exist_ok=True)
config_file_path = config_path / 'presenteur_config.yaml'
log_path.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] -> %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S%p",
    handlers=[
        logging.FileHandler(
            f"{user_log_dir(APP_NAME)}/presenteur-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}.log"
        ),
        logging.StreamHandler(sys.stdout)
    ]
)


def main() -> None:
    """ Main Presenteur function, which ties everything together """

    logging.info(f"[PRESENTEUR] Log files are stored in {log_path}")

    parser = argparse.ArgumentParser(
        prog="Presenteur",
        description=
        "A tool providing spotlight overlay or digital laser dot to aid with presentations."
    )

    parser.add_argument('-t', '--toggle', action='store_true')
    parser.add_argument('-s', '--set')
    parser.add_argument('-g', '--get')
    parser.add_argument('-v', '--verbose', action='store_true')

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    config = config_import(config_file_path)

    if check_for_running_instance(config):
        logging.debug("[PRESENTEUR] Another instance is running")

        if args.toggle or args.set or args.get:
            logging.debug("[PRESENTEUR] Executing command against main instance")
            send_command(args, config)

    else:
        app = Presenteur(config, config_file_path)
        app.run(None)
