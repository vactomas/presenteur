#######################################################################################################################
# Name:         Presenteur - config classes
# Description:  Dataclasses for storing config information
#######################################################################################################################

from __future__ import annotations
from dataclasses import dataclass


@dataclass
class PresenteurConfig:
    overlay: OverlayConfig
    spotlight: SpotlightConfig
    laserdot: LaserDotConfig
    ipc_server: IPCServerConfig


@dataclass
class OverlayConfig:
    monitor_id: int


@dataclass
class SpotlightConfig:
    enable: bool
    radius: int
    ring_enable: bool
    ring_thickness: int
    ring_colour: str


@dataclass
class LaserDotConfig:
    enable: bool
    radius: int
    colour: str


@dataclass
class IPCServerConfig:
    address: str
    port: int
