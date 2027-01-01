import mobase
from pathlib import Path
from typing import List, Tuple, Optional, Callable
# Try to import qt 5 else qt 6, the API is mostly common
try:
    from PyQt5 import QtCore, QtGui, QtWidgets
except Exception as e:
    from PyQt6 import QtCore, QtGui, QtWidgets # type:ignore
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

class spacewiz(mobase.IPluginTool):

    org: mobase.IOrganizer
    src_dir: Path
    dialog: QtWidgets.QDialog
    layout: QtWidgets.QVBoxLayout
    scroll_area: Optional[QtWidgets.QScrollArea] = None
    populated_data: bool = False
    ModInfoList = List[Tuple[str, int, str]]
    categories: List[str]
    mods: ModInfoList
    # get_active_mods: Callable[[ModInfoList], ModInfoList] # maybe this can be a iterable, idk!!!

    def __init__(self) -> None:
        super().__init__() # type: ignore

    def init(self, organizer: mobase.IOrganizer) -> bool:
        self.org = organizer
        self.src_dir = Path(self.org.basePath()) / "plugins" / "spacewiz"
        self.initUI()
        return True

    # TODO: Add way to request regeneration
    def populateData(self) -> None:

        if self.populated_data:
            return
        
        self.populated_data = True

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
            modInstallation = Path(mod_.installationFile())
            if not modInstallation.is_absolute():
                modInstallation = modDownloadDir / modInstallation 
            modSize = getSizeOfDirectory(modDir) + getSizeOfFile(modInstallation)
            mods.append((mod_.installationFile(), modSize, modCat))
        
        mods.sort(key = lambda a : a[1], reverse=True)
        self.categories = ["all"] + [category for _, _, category in mods]
        self.headerChoice.addItems(self.categories)

        self.mods = mods
        # self.active_mods = mods
    
    currentCategory: str = "all"
    def updateCategory(self, category_idx: int) -> None:
        self.currentCategory = self.categories[category_idx]
        self.updateUI()

    def filterByCategory(self) -> ModInfoList:
        if self.currentCategory == "all":
            # Dumb python shit
            try:
                return self.mods
            except AttributeError:
                return []
        return [x for x in self.mods if x[2] == self.currentCategory]

    def updateUI(self) -> None:
        if not self.populated_data:
            self.populateData()
        active_mods = self.filterByCategory()
        totalSize = float(sum(s for _, s, _ in active_mods))
        self.headerText.setText(f"Gives installed size + size of installer, TOTAL: {sizeof_fmt(totalSize)}")

        if self.scroll_area:
            self.dialog.layout().removeWidget(self.scroll_area) # Remove old widget
        
        self.scroll_area = QtWidgets.QScrollArea()
        self.direct_child = QtWidgets.QWidget(parent=self.dialog)
        self.form_layout = QtWidgets.QFormLayout(parent=self.direct_child)
        for mod in active_mods:
            modPercentage = QtWidgets.QProgressBar()
            modPercentage.setMaximum(100)
            modPercentage.setMinimum(0)
            percentage = 100.0 * (float(mod[1]) / totalSize)
            modName_ = QtWidgets.QLabel(f"{mod[0]} [{mod[2]}] ({sizeof_fmt(mod[1])})")
            modPercentage.setValue(int(percentage))
            modPercentage.setFormat(f"{percentage:.2f}%")
            self.form_layout.addRow(modName_, modPercentage)

        self.scroll_area.setWidget(self.direct_child)
        self.dialog.layout().addWidget(self.scroll_area)

    def initUI(self) -> None:
        self.dialog = QtWidgets.QDialog()
        self.dialog.setWindowTitle("Spacewiz")
        self.dialog.setMinimumSize(200, 50)
        self.layout = QtWidgets.QVBoxLayout(self.dialog)
        
        self.header = QtWidgets.QHBoxLayout()
        
        self.headerChoice = QtWidgets.QComboBox()
        # self.headerChoice.addItem("all")
        self.headerChoice.currentIndexChanged.connect(self.updateCategory)
        self.header.addWidget(self.headerChoice)

        self.headerText = QtWidgets.QLabel("Gives installed size + size of installer")
        self.header.addWidget(self.headerText)

        self.layout.addLayout(self.header)

    def display(self) -> None:
        self.populateData()
        self.updateUI()
        self.dialog.show()
        return 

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

    def name(self) -> str:
        return "spacewiz"
    
    def description(self) -> str:
        return "Shows how much disk space each mod uses, grouped by separator or category"
    
    def version(self) -> mobase.VersionInfo:
        return mobase.VersionInfo(1, 0, 0, mobase.ReleaseType.FINAL)
    
    def isActive(self) -> bool:
        return True