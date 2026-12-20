# Onderdelen maken in Fusion

[English](README.md) · [Nederlands](README.nl.md) · [Deutsch](README.de.md) · [Français](README.fr.md)

Bouw een lokaal JSON-ontwerp in Autodesk Fusion en exporteer STL, STEP en een geometrisch rapport.

## Afstandsring proberen

Gebruik Autodesk Fusion op Windows of macOS. Download de broncode en laat de map [RecipeStudio](RecipeStudio/) intact. Voeg die als lokaal script toe via Scripts and Add-Ins.

Start het script en kies [washer.json](washer.json) in een beschrijfbare map. Vergelijk STL, STEP en rapport in de nieuwe map naast het recept met de buitenmaat van 24 mm, boring van 8 mm en dikte van 4 mm.

## Een recept aanpassen

Wijzig straal en boring in `parameters`. Waarden met een dollarteken verwijzen naar die namen. Gebruik millimeters en graden. De langere binnencilinder snijdt door beide vlakken. Gebruik vertrouwde JSON tot 1 MiB. De [bouwer](RecipeStudio/builder.py) verwerkt basisvormen, transformaties, patronen en booleaanse bewerkingen. Meshimport verloopt apart.

Controleer ook door AI gemaakte JSON. Het script maakt een nieuw document en exporteert lokaal zonder modelaccount, externe wachtrij of automatische start. De Python-tests gebruiken een nagebootste SDK voor parameters en foutgevallen. Controleer modellering, export en documentgedrag in Fusion.

## Lokaal testen

Voer na de installatie deze opdrachten uit in de hoofdmap van het project.

```sh
python -m unittest discover
```

## Herkomst en documentatie

Ontwikkeld door [OmniTechs](https://omnitechs.nl/) in Nederland. [Lees de handleiding](https://omnitechs.nl/kennisbank/cad-programma-voor-3d-printen-beginners)

[Versies](https://github.com/omnitechs/fusion-recipe-studio/releases) · [Bijdragen](CONTRIBUTING.md) · [Citeren](CITATION.cff) · [MIT-licentie](LICENSE)
