import os
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

os.environ['QT_QPA_PLATFORM'] = 'offscreen'

from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox

from mana_explorer.svg import cropped_svg, detect_symbols
from mana_explorer.window import DEFAULT_SVG, ManaExplorer


class SvgTests(unittest.TestCase):
    def test_detect_and_crop_symbols(self):
        text = '''<svg xmlns="http://www.w3.org/2000/svg"
            xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd">
            <sodipodi:namedview />
            <circle cx="100" cy="80" r="40" />
            <circle cx="100" cy="80" r="40" />
            <circle cx="0" cy="0" r="10" />
            <circle cx="bad" cy="1" />
            <circle cx="20" cy="30" />
        </svg>'''
        symbols = detect_symbols(text)
        self.assertEqual(symbols, [
            {'cx': 100.0, 'cy': 80.0, 'r': 40.0},
            {'cx': 20.0, 'cy': 30.0, 'r': 50.0},
        ])
        root = ET.fromstring(cropped_svg(text, symbols[0]))
        self.assertEqual(root.attrib['viewBox'], '60 40 80 80')
        self.assertEqual(root.attrib['width'], '80')
        self.assertFalse(any(child.tag.endswith('namedview') for child in root))


class WindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_default_file_navigation_and_exports(self):
        window = ManaExplorer()
        self.addCleanup(window.close)
        self.assertEqual(window.path, DEFAULT_SVG)
        self.assertGreater(len(window.symbols), 1)
        window.move(-1)
        self.assertEqual(window.index, len(window.symbols) - 1)
        self.assertEqual(window.items.currentRow(), window.index)

        with tempfile.TemporaryDirectory() as directory:
            for fmt in ('svg', 'png'):
                target = Path(directory) / f'symbol_{fmt}'
                with patch.object(QFileDialog, 'getSaveFileName', return_value=(str(target), '')), \
                     patch.object(QMessageBox, 'information') as success, \
                     patch.object(QMessageBox, 'critical') as error:
                    window.save_current(fmt)
                success.assert_called_once()
                error.assert_not_called()
                output = target.with_suffix(f'.{fmt}')
                self.assertTrue(output.is_file())
                if fmt == 'svg':
                    root = ET.parse(output).getroot()
                    symbol = window.symbols[window.index]
                    self.assertEqual(root.attrib['width'], f'{2*symbol["r"]:g}')
                else:
                    image = QImage(str(output))
                    self.assertFalse(image.isNull())
                    self.assertEqual((image.width(), image.height()), (1024, 1024))


if __name__ == '__main__':
    unittest.main()
