import mobase

from .main import MyPlugin

def createPlugin() -> mobase.IPlugin:
    return MyPlugin()