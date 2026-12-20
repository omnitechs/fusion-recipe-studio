import json
from pathlib import Path
from tempfile import mkdtemp
import adsk.core
from .builder import execute

def run(context):
    app=adsk.core.Application.get()
    ui=app.userInterface
    choose=ui.createFileDialog()
    choose.filter="JSON recipe (*.json)"
    if choose.showOpen()!=adsk.core.DialogResults.DialogOK:
        return
    try:
        path=Path(choose.filename)
        if path.stat().st_size>1048576:
            raise ValueError("Recipe exceeds 1 MiB")
        recipe=json.loads(path.read_text(encoding="utf-8-sig"))
        output=Path(mkdtemp(prefix="part-",dir=path.parent))
        files,report=execute(app,recipe,str(output))
        (output/"report.json").write_text(json.dumps(report,indent=2))
        ui.messageBox("Exported to "+str(output))
    except Exception as error:
        ui.messageBox("Recipe failed: "+str(error))
