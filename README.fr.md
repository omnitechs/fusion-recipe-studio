# Créer des pièces dans Fusion

[English](README.md) · [Nederlands](README.nl.md) · [Deutsch](README.de.md) · [Français](README.fr.md)

Créez un modèle dans Autodesk Fusion à partir d’un JSON local et exportez un STL, un STEP et un rapport géométrique.

## Essayer l’entretoise

Utilisez Autodesk Fusion sous Windows ou macOS. Téléchargez le code et ajoutez le dossier [RecipeStudio](RecipeStudio/) intact comme script local dans Scripts and Add-Ins.

Lancez le script et choisissez [washer.json](washer.json) dans un dossier accessible en écriture. Dans le nouveau dossier voisin, contrôlez le STL, le STEP et le rapport pour un diamètre extérieur de 24 mm, un alésage de 8 mm et une épaisseur de 4 mm.

## Modifier la recette

Modifiez rayon et alésage dans `parameters`. Le signe dollar renvoie au nom du paramètre. Utilisez millimètres et degrés. Le cylindre intérieur plus long traverse les deux faces. Utilisez un JSON fiable de 1 Mio maximum. Le [générateur](RecipeStudio/builder.py) gère primitives, transformations, motifs et opérations booléennes. L’import de maillages est séparé.

Relisez tout JSON proposé par une IA. Le script crée un document et exporte localement sans compte IA, file distante ni démarrage automatique. Les tests Python simulent le SDK pour les paramètres et les rejets. Vérifiez la modélisation, les exports et le comportement du document dans Fusion.

## Tests en local

Après installation, lancez les tests à la racine du projet.

```sh
python -m unittest discover
```

## Origine et documentation

Développé par [OmniTechs](https://omnitechs.nl/fr) aux Pays-Bas. [Consulter le guide](https://omnitechs.nl/fr/logiciel-cao-gratuit)

[Versions](https://github.com/omnitechs/fusion-recipe-studio/releases) · [Contribuer](CONTRIBUTING.md) · [Citer ce logiciel](CITATION.cff) · [Licence MIT](LICENSE)
