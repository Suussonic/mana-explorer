"""Interface graphique de l'explorateur de mana."""

import xml.etree.ElementTree as ET
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QFileDialog, QFrame, QHBoxLayout, QLabel, QListWidget, QMainWindow,
    QMenu, QMessageBox, QPushButton, QVBoxLayout, QWidget,
)

from .render import render_svg
from .svg import Symbol, cropped_svg, detect_symbols

DEFAULT_SVG = Path(__file__).resolve().parent.parent / 'assets' / 'mana.svg'


class ManaExplorer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Explorateur de mana SVG')
        self.resize(850, 620)
        self.path: Path | None = None
        self.svg_text = ''
        self.symbols: list[Symbol] = []
        self.index = 0

        central = QWidget()
        self.setCentralWidget(central)
        main = QVBoxLayout(central)

        top = QHBoxLayout()
        open_btn = QPushButton('Ouvrir un SVG…')
        open_btn.clicked.connect(self.open_file)
        self.file_label = QLabel('Aucun fichier chargé')
        top.addWidget(open_btn)
        top.addWidget(self.file_label, 1)
        main.addLayout(top)

        body = QHBoxLayout()
        left = QVBoxLayout()
        left.addWidget(QLabel('Choisir un mana'))
        self.items = QListWidget()
        self.items.currentRowChanged.connect(self.select_index)
        self.items.setMinimumWidth(150)
        left.addWidget(self.items)
        body.addLayout(left)

        right = QVBoxLayout()
        self.title = QLabel('Sélectionne un symbole')
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet('font-size: 18px; font-weight: bold;')
        self.preview = QLabel('L’aperçu SVG apparaîtra ici')
        self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setMinimumSize(360, 360)
        self.preview.setFrameShape(QFrame.Shape.StyledPanel)
        self.preview.setStyleSheet('background: #eeeeee;')
        self.coords = QLabel('')
        self.coords.setAlignment(Qt.AlignCenter)
        right.addWidget(self.title)
        right.addWidget(self.preview, 1)
        right.addWidget(self.coords)
        body.addLayout(right, 1)
        main.addLayout(body, 1)

        bottom = QHBoxLayout()
        prev = QPushButton('◀ Précédent')
        prev.clicked.connect(lambda: self.move(-1))
        nxt = QPushButton('Suivant ▶')
        nxt.clicked.connect(lambda: self.move(1))
        export_btn = QPushButton('Exporter ▾')
        export_menu = QMenu(export_btn)
        export_svg = export_menu.addAction('Exporter en SVG…')
        export_png = export_menu.addAction('Exporter en PNG…')
        export_svg.triggered.connect(lambda: self.save_current('svg'))
        export_png.triggered.connect(lambda: self.save_current('png'))
        export_btn.setMenu(export_menu)
        bottom.addWidget(prev)
        bottom.addWidget(nxt)
        bottom.addStretch(1)
        bottom.addWidget(export_btn)
        main.addLayout(bottom)

        if DEFAULT_SVG.exists():
            self.load_file(DEFAULT_SVG)

    def open_file(self):
        name, _ = QFileDialog.getOpenFileName(
            self, 'Choisir un fichier SVG', '', 'Fichiers SVG (*.svg)'
        )
        if name:
            self.load_file(Path(name))

    def load_file(self, path: Path):
        try:
            text = path.read_text(encoding='utf-8-sig')
            symbols = detect_symbols(text)
            if not symbols:
                raise ValueError('Aucun cercle de fond détecté dans ce SVG.')
        except (OSError, UnicodeError, ET.ParseError, ValueError) as error:
            QMessageBox.critical(self, 'Erreur', str(error))
            return
        self.path, self.svg_text, self.symbols = path, text, symbols
        self.file_label.setText(f'{path.name} — {len(symbols)} symboles détectés')
        self.items.blockSignals(True)
        self.items.clear()
        for i in range(len(symbols)):
            self.items.addItem(f'Mana {i+1:02d}')
        self.items.blockSignals(False)
        self.items.setCurrentRow(0)
        self.show_symbol(0)

    def select_index(self, index: int):
        if 0 <= index < len(self.symbols):
            self.show_symbol(index)

    def move(self, amount: int):
        if self.symbols:
            self.index = (self.index + amount) % len(self.symbols)
            self.items.setCurrentRow(self.index)
            self.show_symbol(self.index)

    def show_symbol(self, index: int):
        if not 0 <= index < len(self.symbols):
            return
        self.index = index
        symbol = self.symbols[index]
        self.title.setText(f'Mana {index+1:02d}')
        self.coords.setText(
            f'Position dans le SVG : x={symbol["cx"]:g}, y={symbol["cy"]:g}'
        )
        data = cropped_svg(self.svg_text, symbol)
        try:
            image = render_svg(data, 360)
        except ValueError:
            self.preview.setText('Impossible d’afficher ce SVG.')
            return
        self.preview.setPixmap(QPixmap.fromImage(image).scaled(
            360, 360, Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ))

    def save_current(self, fmt: str = 'svg'):
        if not self.symbols:
            QMessageBox.information(self, 'Aucun symbole', 'Ouvre d’abord un fichier SVG.')
            return

        fmt = fmt.lower()
        if fmt == 'png':
            name, _ = QFileDialog.getSaveFileName(
                self, 'Exporter le mana en PNG', f'mana_{self.index+1:02d}.png',
                'Image PNG (*.png)'
            )
        else:
            name, _ = QFileDialog.getSaveFileName(
                self, 'Exporter le mana en SVG', f'mana_{self.index+1:02d}.svg',
                'Fichier SVG (*.svg)'
            )
        if not name:
            return

        suffix = '.png' if fmt == 'png' else '.svg'
        if not name.lower().endswith(suffix):
            name += suffix
        try:
            data = cropped_svg(self.svg_text, self.symbols[self.index])
            if fmt == 'png':
                image = render_svg(data, 1024)
                if not image.save(name, 'PNG'):
                    raise OSError('Impossible d’enregistrer le PNG.')
            else:
                Path(name).write_bytes(data)
            QMessageBox.information(self, 'Export terminé', f'Symbole enregistré :\n{name}')
        except (OSError, ET.ParseError, ValueError) as error:
            QMessageBox.critical(self, 'Erreur d’export', str(error))
