# Bauteile in Fusion erzeugen

[English](README.md) · [Nederlands](README.nl.md) · [Deutsch](README.de.md) · [Français](README.fr.md)

Erstelle in Autodesk Fusion ein Modell aus einer lokalen JSON-Datei und exportiere STL, STEP und einen Geometriebericht.

## Distanzring ausprobieren

Du brauchst Autodesk Fusion unter Windows oder macOS. Lade den Quellcode herunter und füge den vollständigen Ordner [RecipeStudio](RecipeStudio/) über Scripts and Add-Ins als lokales Skript hinzu.

Starte das Skript und wähle [washer.json](washer.json) in einem beschreibbaren Ordner. Prüfe STL, STEP und Bericht im neuen Nachbarordner auf 24 mm Außendurchmesser, 8 mm Bohrung und 4 mm Dicke.

## Bauplan anpassen

Ändere Radius und Bohrung in `parameters`. Ein Dollarzeichen verweist auf den Parameternamen. Verwende Millimeter und Grad. Der längere Innenzylinder durchstößt beide Flächen. Nutze vertrauenswürdige JSON bis 1 MiB. Der [Modellgenerator](RecipeStudio/builder.py) unterstützt Grundkörper, Transformationen, Muster und boolesche Operationen. Netzimporte erfolgen separat.

Prüfe auch KI-generierte JSON. Das Skript erstellt ein Dokument und exportiert lokal ohne KI-Konto, externe Warteschlange oder Autostart. Python-Tests prüfen Parameter und Fehlerfälle mit einer SDK-Attrappe. Modellierung, Export und Dokumentverhalten müssen in Fusion geprüft werden.

## Lokal testen

Führe die Tests nach der Installation im Projektverzeichnis aus.

```sh
python -m unittest discover
```

## Herkunft und Dokumentation

Entwickelt von [OmniTechs](https://omnitechs.nl/de) in den Niederlanden. [Zum Leitfaden](https://omnitechs.nl/de/beste-cad-software-fuer-3d-druck-einsteiger-womit-sie-anfangen)

[Versionen](https://github.com/omnitechs/fusion-recipe-studio/releases) · [Mitmachen](CONTRIBUTING.md) · [Zitieren](CITATION.cff) · [MIT-Lizenz](LICENSE)
