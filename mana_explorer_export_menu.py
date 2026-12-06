#!/usr/bin/env python3
"""Lance l'explorateur de symboles mana SVG."""

import sys

from PySide6.QtWidgets import QApplication

from mana_explorer.svg import cropped_svg as cropped_svg
from mana_explorer.svg import detect_symbols as detect_symbols
from mana_explorer.svg import lname as lname
from mana_explorer.window import DEFAULT_SVG as DEFAULT_SVG
from mana_explorer.window import ManaExplorer


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = ManaExplorer()
    window.show()
    sys.exit(app.exec())
