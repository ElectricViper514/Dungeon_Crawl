"""Run with Python 3 to install this title for the current user."""
import os
import shutil
import sys
import tempfile

from pathlib import Path

TERMS = 'This software is provided "as is", without warranties of any kind. Bugs or\nunfinished features may cause unexpected behavior, crashes or lost progress.\n\nBy installing or using this software, you acknowledge these risks and agree\nto use it at your own discretion. Nothing in this agreement limits your\nstatutory rights under applicable law.'


def accept_disclaimer():
    root = os.environ.get("LOCALAPPDATA") or os.environ.get("HOME") or os.environ.get("USERPROFILE")
    marker = Path(root) / ".vbs-games" / "DungeonCrawlClassic" / "accepted.txt" if root else None
    try:
        if marker and marker.read_bytes() == TERMS.encode("utf-8"):
            return True
    except OSError:
        pass

    print("Dungeon Crawl Classic | Software Disclaimer and User Agreement\n")
    print(TERMS)
    try:
        if input("\n[I] I agree    [D] Decline (default) > ").strip().lower() not in ("i", "i agree"):
            return False
        remember = input("Don't show this again? [y/N] > ").strip().lower() in ("y", "yes")
    except EOFError:
        return False
    if remember:
        try:
            if marker:
                marker.parent.mkdir(parents=True, exist_ok=True)
                marker.write_bytes(TERMS.encode("utf-8"))
            else:
                print("No user profile available. You will be asked again.")
        except OSError:
            print("Could not save your choice. You will be asked again.")
    return True


def install():
    payload = Path(__file__).resolve().with_name("Dungeon_Crawl.py")
    destination = Path.home() / "Games" / "DungeonCrawlClassic"
    if destination.exists():
        sys.exit(f"Already installed at {destination}. Move that folder before reinstalling.")
    if not (payload.is_dir() if payload.name == "Build" else payload.is_file()):
        sys.exit(f"Missing release payload: {payload}")
    print(f"Install Dungeon Crawl Classic in {destination}")
    if not accept_disclaimer():
        sys.exit("Installation cancelled.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        staged = Path(temp) / "game"
        if payload.is_dir():
            shutil.copytree(payload, staged, symlinks=True)
        else:
            staged.mkdir()
            shutil.copy2(payload, staged)
        staged.rename(destination)
    print(f"Installed in {destination}")


if __name__ == "__main__":
    install()
