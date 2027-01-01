# spacewiz

A [Mod Organizer 2](https://github.com/ModOrganizer2/modorganizer) tool plugin that shows where your disk space goes. It lists every mod in the active profile with its size, sorted from largest to smallest, along with each mod's share of the total.

## What it measures

For each mod, spacewiz adds up:

- the installed mod folder, and
- the archive it was installed from, in MO2's downloads folder.

Mods are grouped by the **separator** they sit under in the mod list. A mod that is not under a separator falls back to its first MO2 category. Pick a group from the drop-down to see only those mods and their combined size. Foreign mods (files MO2 doesn't manage, such as the base game's DLC) and separators themselves are skipped.

## Install

1. Create a folder named `spacewiz` in MO2's `plugins` directory.
2. Copy `__init__.py` and `main.py` into it.
3. Restart MO2. **spacewiz** appears in the Tools menu (the puzzle-piece icon).

It works with the PyQt5 builds of MO2 and the newer PyQt6 builds.

## Branches

- `master`: spacewiz, the size viewer described above.
- `patchwiz`: an unfinished experiment. It reads installers' `ModuleConfig.xml` to work out which plugins (ESPs) depend on which, to help you find missing compatibility patches.
