import mobase

from .main import spacewiz

def createPlugin() -> mobase.IPlugin:
    return spacewiz()