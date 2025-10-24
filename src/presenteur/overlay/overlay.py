#######################################################################################################################
# Name:         Presenteur - Overlay
# Description:  Definition of the overlay behaviour of Presenteur
#######################################################################################################################

from ctypes import CDLL

CDLL('libgtk4-layer-shell.so')

import gi

gi.require_version("Gtk", "4.0")
gi.require_version('Gtk4LayerShell', '1.0')
gi.require_version("GLib", "2.0")

from gi.repository import Gtk, Gdk
from gi.repository import Gtk4LayerShell as LayerShell
import cairo

from presenteur.config import PresenteurConfig

import math
import platform

import logging

logger = logging.getLogger(__name__)


class PresenteurOverlay(Gtk.ApplicationWindow):

    def __init__(self, config: PresenteurConfig) -> None:
        logger.debug("[OVERLAY] Creating overlay window...")
        super().__init__()

        self.set_decorated(False)

        # Retrieve display geometry
        # Find a way to figure out the active display or at least add a way to set which display will be chosen
        display = Gdk.Display().get_default()
        monitor = display.get_monitors()[config.overlay.monitor_id]
        self.display_height = monitor.get_geometry().height
        self.display_width = monitor.get_geometry().width

        if platform.system() == "Linux":
            LayerShell.init_for_window(self)
            LayerShell.set_monitor(self, monitor)
            LayerShell.set_layer(self, LayerShell.Layer.OVERLAY)
            LayerShell.set_keyboard_mode(self, LayerShell.KeyboardMode.EXCLUSIVE)
            LayerShell.set_exclusive_zone(self, -1)

            # Anchor the layer to the edges of a screen
            for edge in [
                LayerShell.Edge.LEFT, LayerShell.Edge.RIGHT, LayerShell.Edge.TOP,
                LayerShell.Edge.BOTTOM
            ]:
                LayerShell.set_anchor(self, edge, True)

            self.layer_shell = LayerShell

        # elif platform.system() == "Windows":
        #     # TO-DO

        else:
            logger.critical(f"{platform.system()} is not a supported platform. Exiting...")
            raise Exception(f"{platform.system()} is not a supported platform")

        # Spotlight state
        self.pointer_x = None
        self.pointer_y = None
        self.config = config

        overlay_css = """
            window {
                background-color: transparent;
                background-image: none;
                box-shadow: none;
            }
        """

        css_provider = Gtk.CssProvider()
        css_provider.load_from_data(overlay_css)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), css_provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        self.set_css_classes(['overlay_background'])

        # Init the drawing area
        self.drawing_area = Gtk.DrawingArea()
        self.drawing_area.set_size_request(self.display_width, self.display_height)
        self.drawing_area.set_draw_func(self.on_draw, None)

        # Set the drawing area as the child of the overlay window
        self.set_child(self.drawing_area)

        # Key controller
        key_controller = Gtk.EventControllerKey()
        key_controller.connect('key-pressed', self.on_key_pressed)
        self.add_controller(key_controller)

        # Mouse controller
        mouse_controller = Gtk.EventControllerMotion()
        mouse_controller.connect('motion', self.on_mouse_move)
        self.add_controller(mouse_controller)

        self.present()

    def on_key_pressed(self, controller, keyval, keycode, state) -> bool:
        """ Handle keyboard key presses """
        key = Gdk.keyval_name(keyval)

        if key in ['v', 'Escape']:
            self.hide()

        self.drawing_area.queue_draw()
        return True

    def on_mouse_move(self, motion, x, y) -> bool:
        """ Handle mouse movement to update spotlight position """

        self.pointer_x = x
        self.pointer_y = y

        self.drawing_area.queue_draw()
        return True

    def on_draw(self, area, cr, width, height, data) -> None:
        """ Draw the overlay """

        # Transparency by default
        cr.set_operator(cairo.OPERATOR_CLEAR)
        cr.paint()

        # If nothing is enabled, just return
        if not self.config.spotlight.enable and not self.config.laserdot.enable:
            return

        # Start drawing over the transparent overlay
        cr.set_operator(cairo.OPERATOR_OVER)

        # Draw the spotlight
        if self.config.spotlight.enable:
            # Draw dim background
            cr.set_source_rgba(0, 0, 0, 0.65)
            cr.paint()

            if self.pointer_x is not None and self.pointer_y is not None:

                # Create spotlight hole (cut out the circle)
                cr.set_operator(cairo.OPERATOR_DEST_OUT)
                cr.set_source_rgba(1, 1, 1, 1.0)
                cr.arc(self.pointer_x, self.pointer_y, self.config.spotlight.radius, 0, 2 * math.pi)
                cr.fill()

                # Back to normal compositing for the ring
                cr.set_operator(cairo.OPERATOR_OVER)

                # Draw ring around spotlight
                cr.set_line_width(self.config.spotlight.ring_thickness)
                cr.set_source_rgba(
                    self.config.spotlight.ring_colour[0], self.config.spotlight.ring_colour[1],
                    self.config.spotlight.ring_colour[2], self.config.spotlight.ring_colour[3]
                )
                cr.arc(self.pointer_x, self.pointer_y, self.config.spotlight.radius, 0, 2 * math.pi)
                cr.stroke()

        if self.config.laserdot.enable and self.pointer_x is not None and self.pointer_y is not None:
            # Draw the laserdot point
            cr.set_source_rgba(
                self.config.laserdot.colour[0], self.config.laserdot.colour[1],
                self.config.laserdot.colour[2], self.config.laserdot.colour[3]
            )
            cr.arc(self.pointer_x, self.pointer_y, self.config.laserdot.radius, 0, 2 * math.pi)
            cr.fill()
