import mobase

from .main import patchwiz

def createPlugin() -> mobase.IPlugin:
    return patchwiz()