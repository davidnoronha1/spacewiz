import mobase
from pathlib import Path
from typing import List, Tuple
from PyQt5 import QtCore, QtGui, QtWidgets
# import os
# import uuid

def getSizeOfFile(pth: Path) -> int:
    size = 0
    try:
        size = pth.stat().st_size
    except Exception as e:
        pass
    return size

def getSizeOfDirectory(pth: Path) -> int:
    _s: int = 0
    for file in pth.rglob('*'):
        _s += getSizeOfFile(file)
    return _s

def sizeof_fmt(num: float, suffix: str ="B") -> str:
    for unit in ("", "Ki", "Mi", "Gi", "Ti", "Pi", "Ei", "Zi"):
        if abs(num) < 1024.0:
            return f"{num:3.1f}{unit}{suffix}"
        num /= 1024.0
    return f"{num:.1f}Yi{suffix}"


# return sum(os.stat(str(file.as_posix())).st_size for file in pth.rglob('*'))

class MyPlugin(mobase.IPluginTool):

    org: mobase.IOrganizer
    src_dir: Path
    dialog: QtWidgets.QDialog
    layout: QtWidgets.QVBoxLayout
    # dataLayout: QtWidgets.QFormLayout

    def __init__(self) -> None:
        super().__init__() # type: ignore

    def init(self, organizer: mobase.IOrganizer) -> bool:
        self.org = organizer
        self.src_dir = Path(self.org.basePath()) / "plugins" / "spacewiz"
        self.initUI()
        return True

    # For now just mods lol
    def gatherData(self) -> None:
        mods: List[Tuple[str, int, str]] = []
        modList = self.org.modList()
        lastSep: str = "uncategorized"
        modDownloadDir = Path(self.org.downloadsPath())
        
        for modName in modList.allModsByProfilePriority():
            mod_ = modList.getMod(modName)
            
            if mod_.isSeparator():
                lastSep = modName[0:-len("_separator")]
                continue
            elif mod_.isForeign():
                continue

            mod_categories = mod_.categories()
            modCat = mod_categories[0] if lastSep == "uncategorized" and len(mod_categories) > 0 else lastSep
            modDir = Path(mod_.absolutePath())
            modSize = getSizeOfDirectory(modDir) + getSizeOfFile(modDownloadDir / Path(mod_.installationFile()))
            mods.append((mod_.installationFile(), modSize, modCat))
        
        mods.sort(key = lambda a : a[1], reverse=True)
        totalSize = float(sum(s for _, s, _ in mods))

        self.scroll_area = QtWidgets.QScrollArea()
        self.direct_child = QtWidgets.QWidget(parent=self.dialog)
        self.form_layout = QtWidgets.QFormLayout(parent=self.direct_child)
        # self.list = QtWidgets.QListWidget(parent = self.dialog)
        for mod in mods:
            modPercentage = QtWidgets.QProgressBar()
            modPercentage.setMaximum(100)
            modPercentage.setMinimum(0)
            percentage = 100.0 * (float(mod[1]) / totalSize)
            modName_ = QtWidgets.QLabel(f"{mod[0]} [{mod[2]}] ({sizeof_fmt(mod[1])})")
            modPercentage.setValue(int(percentage))
            modPercentage.setFormat(f"{percentage:.2f}%")
            # modPercentage.setAlignment(alignment=QtCore.Qt.AlignHCenter)
            modPercentage.setOrientation(QtCore.Qt.Horizontal)
            self.form_layout.addRow(modName_, modPercentage)
        # self.layout.addWidget(self.list)
        self.scroll_area.setWidget(self.direct_child)
        self.dialog.layout().addWidget(self.scroll_area)

    def initUI(self) -> None:
        self.dialog = QtWidgets.QDialog()
        self.dialog.setWindowTitle("Spacewiz")
        self.dialog.setWindowFlags(QtCore.Qt.WindowTitleHint | QtCore.Qt.WindowCloseButtonHint) # type: ignore
        self.dialog.setMinimumSize(200, 50)
        self.layout = QtWidgets.QVBoxLayout(self.dialog)
        # testing_title = QtWidgets.QLabel("HELLO WORLD")
        # self.layout.addWidget(testing_title)

    def author(self) -> str:
        return "undefinedDarkness"
    
    def displayName(self) -> str:
        return "spacewiz"
    
    def settings(self) -> List[mobase.PluginSetting]:
        return []
    
    def icon(self) -> QtGui.QIcon:
        return QtGui.QIcon("home") # Figure out what is going on
    
    def tooltip(self) -> str:
        return self.description()

    def display(self) -> None:
        self.gatherData()
        self.dialog.show()
        return 

    def name(self) -> str:
        return "spacewiz"
    
    def description(self) -> str:
        return "a plugin description"
    
    def version(self) -> mobase.VersionInfo:
        return mobase.VersionInfo(1, 0, 0, mobase.ReleaseType.FINAL)
    
    def isActive(self) -> bool:
        return True