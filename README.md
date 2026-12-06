# Mana Explorer

Mana Explorer est une application permettant d'explorer les symboles
de mana d'un fichier SVG, de les prévisualiser individuellement et de les
exporter en SVG ou en PNG. Elle est développée en Python avec PySide6.

## Utilisation

Au démarrage, l'application charge automatiquement `assets/mana.svg`.

1. Sélectionnez un symbole dans la liste ou utilisez les boutons de navigation.
2. Consultez son aperçu et sa position dans le SVG.
3. Cliquez sur **Exporter**, puis choisissez SVG ou PNG. L'export PNG est
   transparent et mesure 1024 × 1024 pixels.

Le bouton **Ouvrir un SVG** permet de choisir un autre fichier. La détection
repose sur les cercles de fond du SVG : les fichiers sans cercles compatibles
ne seront pas reconnus.

## Installation et lancement sous Windows

Il faut Python 3.10 ou plus récent et `pip`. Dans PowerShell, placez-vous dans
le dossier du projet, puis exécutez :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install PySide6
.\.venv\Scripts\python.exe mana_explorer_export_menu.py
```

Le SVG fourni doit rester dans `assets/mana.svg` pour être chargé
automatiquement.

## Créer un exécutable Windows

Depuis Windows, après avoir créé l'environnement virtuel et installé PySide6
comme indiqué ci-dessus, installez PyInstaller et construisez l'application :

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --onedir --windowed --name ManaExplorer --add-data "assets;assets" mana_explorer_export_menu.py
```

Lancez ensuite `dist\ManaExplorer\ManaExplorer.exe`. Pour déplacer
l'application, conservez **tout le dossier** `dist\ManaExplorer` : l'exécutable
a besoin des fichiers qu'il contient, notamment du SVG intégré.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Structure du projet

- `mana_explorer_export_menu.py` : point d'entrée de l'application.
- `mana_explorer/svg.py` : détection et découpage des symboles.
- `mana_explorer/render.py` : rendu des SVG en images.
- `mana_explorer/window.py` : interface graphique et export.
- `assets/mana.svg` : image chargée par défaut.
- `tests/` : tests de détection, de navigation et d'export.

## Crédits et droits de l'image

Le fichier [`assets/mana.svg`](assets/mana.svg) provient du projet
[`micku/mana-cost`](https://github.com/micku/mana-cost/). Celui-ci crédite
également les symboles vectoriels de **Goblin Hero**.

## Licence

Le code du projet est distribué sous [licence MIT](LICENSE). L'image tierce et
les dépendances conservent leurs propres conditions.
