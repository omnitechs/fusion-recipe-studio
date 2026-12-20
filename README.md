# Fusion Recipe Studio

[English](README.md) · [Nederlands](README.nl.md) · [Deutsch](README.de.md) · [Français](README.fr.md)

Build a local JSON design in Autodesk Fusion and export STL, STEP and a geometry report.



## Try the spacer

Requires Autodesk Fusion on Windows or macOS. Download the source and keep the RecipeStudio directory intact.

1. Add the [RecipeStudio folder](RecipeStudio/) as a local script in Fusion’s Scripts and Add-Ins dialog.
2. Run the script and select [washer.json](washer.json) from a writable folder.
3. Inspect the new part folder beside the recipe. Check the STL, STEP and report against a nominal outside diameter of 24 mm, 8 mm bore and 4 mm thickness.

## Edit a recipe

Change the radius and bore in the parameters object. Values beginning with a dollar sign refer to those names. Dimensions use millimetres and angles use degrees. The longer inner cylinder cuts fully through both faces. Use trusted JSON, up to 1 MiB. The [builder](RecipeStudio/builder.py) handles primitives, transformations, patterns and Boolean operations. Mesh imports require another workflow.

**Can an AI prepare the input?** It can draft a recipe. Review the JSON before running it. The script has no model account, remote queue or automatic startup. It creates a new document and exports locally.

The Python tests cover recipe parameters and rejection paths using a stub SDK. Native modelling, export formats and document behaviour require verification inside Fusion.

## Test locally

Run from the repository root after installing the dependencies above.

```sh
python -m unittest discover
```

## Source and further reading

Built by [OmniTechs](https://omnitechs.nl/) in the Netherlands. [Read the workshop guide on CAD software for printing](https://omnitechs.nl/en/knowledge-base/cad-software-for-3d-printing-beginners).

[Download a release](https://github.com/omnitechs/fusion-recipe-studio/releases) · [Contribute](CONTRIBUTING.md) · [Cite this software](CITATION.cff) · [MIT license](LICENSE)
