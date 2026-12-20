import json,unittest,sys,types
from unittest.mock import patch
from pathlib import Path
sdk=types.ModuleType("adsk")
sdk.core=types.ModuleType("adsk.core")
sdk.fusion=types.ModuleType("adsk.fusion")
with patch.dict(sys.modules,{"adsk":sdk,"adsk.core":sdk.core,"adsk.fusion":sdk.fusion}):
    from RecipeStudio.builder import resolve,RecipeError,Builder,execute
class TestRecipe(unittest.TestCase):
    def test_example(self):
        recipe=json.loads(Path("washer.json").read_text())
        radii=[resolve(c["radius"],recipe["parameters"]) for c in recipe["root"]["children"]]
        self.assertEqual(radii,[12,4])
    def test_unknown_parameter(self):
        with self.assertRaises(RecipeError):resolve("$missing",{})
    def test_version(self):
        with self.assertRaises(RecipeError):execute(None,{"version":2},".")
    def test_unknown_operation(self):
        with self.assertRaises(RecipeError):Builder.build(object(),{"op":"unknown"})
