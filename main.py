import mobase
import sys
from pathlib import Path
from typing import List, Tuple, Optional, Callable, Dict
from os import path as os_path
import re
import ctypes
# sys.path.append("C:/Modding/MO2/plugins/patchwiz/libs")

# import py7zr
# import rarfile
# import zipfile

# Try to import qt 5 else qt 6, the API is mostly common
try:
    from PyQt5 import QtCore, QtGui, QtWidgets
except Exception as e:
    from PyQt6 import QtCore, QtGui, QtWidgets  # type:ignore

importedArchiveModules = False
class mod:
    esps: List[str]
    installationFile: Path
    lookingForEsps: List[str]
    def __init__(self,  _esps: str, _inst: Path) -> None:
        self.esps = [ _esps ]
        self.installationFile = _inst
        pass

matchPattern = re.compile(r'<fileDependency file="([^"]+)" state="Active"/>')
def extractDepsFromModuleConfigXML(input: str) -> List[str]:
    return [match.group(1) for match in matchPattern.finditer(input) ]

class patchwiz(mobase.IPluginTool):
    org: mobase.IOrganizer
    downloadDir: Path

    def getInstallationFileForMod(self, mod: mobase.IModInterface) -> Path:
        pth = Path(mod.installationFile())
        if not pth.is_absolute():
            pth = self.downloadDir / pth
        return pth

    def __init__(self) -> None:
        super().__init__()  # type: ignore

    def init(self, organizer: mobase.IOrganizer) -> bool:
        self.org = organizer
        self.downloadDir = Path(self.org.downloadsPath())
        
        self.src_dir = Path(self.org.basePath()) / "plugins" / self.name()
        sys.path.append(str(self.src_dir / "libs"))

        self.dialog = QtWidgets.QDialog()
        self.dialog.setWindowTitle("patch wizard")
        self.layout = QtWidgets.QVBoxLayout(self.dialog)
        self.progress_text = QtWidgets.QLabel(f"Starting", parent=self.dialog)
        self.layout.addWidget(self.progress_text)
        self.progress = QtWidgets.QProgressBar(parent=self.dialog)
        self.layout.addWidget(self.progress)
        return True
    

    runOnce = False
    def runPatchWizard(self) -> None:
        if self.runOnce:
            return
        
        self.runOnce = True
        # Need to assemble list of plugin and every esp that it contains
        self.mods: Dict[str, mod] = {}
        pluginList = self.org.pluginList()
        pluginNames = pluginList.pluginNames()
        modList = self.org.modList()

        for pluginName in pluginNames:
            pluginSource = pluginList.origin(pluginName)
            try:
                self.mods[pluginSource].esps.append(pluginName)
            except KeyError:
                _mod = modList.getMod(pluginSource)
                if _mod == None:
                    continue
                _installationFile = self.getInstallationFileForMod(_mod)
                self.mods[pluginSource] = mod(pluginName, _installationFile)

        # import py7zr # now paths should be okay!
        # import zipfile
        # import rarfile
        # self.imports_py7zr = py7zr
        # self.imports_zipfile = zipfile
        # self.imports_rarlib = rarfile

        dumpText = ""
        for modName, mod__ in self.mods.items():
            mod__.lookingForEsps = self.examineFOMOD(mod__.installationFile)
            dumpText += f"{modName} : {','.join(mod__.lookingForEsps)}\n"
        self.progress_text.setText(dumpText)

    def examineFOMOD(self, pth: Path) -> List[str]:
        if pth.suffix == '.7z':
            with py7zr.SevenZipFile(pth, 'r') as zipf:
                for file in zipf.getnames():
                    if Path(file).name == "ModuleConfig.xml":
                        resp: str = zipf.read([file])[file].read().decode()
                        return extractDepsFromModuleConfigXML(resp)
        elif pth.suffix == '.zip':
            with zipfile.ZipFile(pth, 'r') as zipf:
                for file in zipf.namelist():
                    if Path(file).name == "ModuleConfig.xml":
                        _resp: str = zipf.open(file).read().decode()
                        return extractDepsFromModuleConfigXML(_resp)
        elif pth.suffix == '.rar':
            with rarfile.RarFile(pth, 'r') as zipf:
                for file in zipf.namelist():
                    if Path(file).name == "ModuleConfig.xml":
                        __resp: str = zipf.open(file).read().decode()
                        return extractDepsFromModuleConfigXML(__resp)
        return []

    def display(self) -> None:
        self.runPatchWizard()
        self.dialog.show()
        return

    def author(self) -> str:
        return "undefinedDarkness"

    def displayName(self) -> str:
        return "patchwiz"

    def settings(self) -> List[mobase.PluginSetting]:
        return []

    def icon(self) -> QtGui.QIcon:
        return QtGui.QIcon("home")  # Figure out what is going on

    def tooltip(self) -> str:
        return self.description()

    def name(self) -> str:
        return "patchwiz"

    def description(self) -> str:
        return "a plugin description"

    def version(self) -> mobase.VersionInfo:
        return mobase.VersionInfo(1, 0, 0, mobase.ReleaseType.FINAL)

    def isActive(self) -> bool:
        return True
