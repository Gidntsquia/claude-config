#!/usr/bin/env python3
"""Point the Windows Terminal profile for this WSL distro at tmux-quad, in a Nerd Font.

Usage: wt-profile.py <settings.json> <distro> <commandline> <font face> [--default]
       wt-profile.py --check <settings.json> <distro> <commandline>

--default also makes that profile the one new Windows Terminal windows open with (defaultProfile).
--check exits 0 when the distro's profile runs <commandline>, 1 otherwise; it changes nothing.
"""

import json
import sys


def read_settings(path, distro, command):
    try:
        with open(path, encoding="utf-8-sig") as file:
            return json.load(file)
    except json.JSONDecodeError:
        sys.exit(
            f'{path} has comments or is not plain JSON; add "commandline": "{command}" to the {distro} profile by hand'
        )


def wsl_profiles(settings, distro):
    return [
        profile
        for profile in settings.get("profiles", {}).get("list", [])
        if profile.get("source") == "Microsoft.WSL" and profile.get("name") == distro
    ]


def check(path, distro, command):
    profiles = wsl_profiles(read_settings(path, distro, command), distro)
    runs = any(profile.get("commandline") == command for profile in profiles)
    print(f"Windows Terminal {distro} profile {'runs' if runs else 'does not run'} tmux-quad")
    return 0 if runs else 1


def change(path, distro, command, font, make_default):
    settings = read_settings(path, distro, command)
    profiles = wsl_profiles(settings, distro)
    if not profiles:
        sys.exit(f"no Windows Terminal profile for WSL distro {distro!r}")
    guid, old_default = profiles[0].get("guid"), settings.get("defaultProfile")
    is_set = all(
        profile.get("commandline") == command and profile.get("font", {}).get("face") == font for profile in profiles
    )
    if is_set and (not make_default or old_default == guid):
        default = " and is the default" if make_default else ""
        print(f"Windows Terminal {distro} profile already runs tmux-quad in {font}{default}")
        return

    for profile in profiles:
        profile["commandline"] = command
        profile.setdefault("font", {})["face"] = font
    if make_default and guid:
        settings["defaultProfile"] = guid
    with open(path, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)
        file.write("\n")
    print(f"Windows Terminal {distro} profile now runs tmux-quad in {font}")
    if make_default and guid and old_default != guid:
        print(
            "  and is the default profile; to undo, pick your old default in Windows Terminal > Settings > Startup"
            f" (was {old_default})"
        )


def main():
    flags = ("--check", "--default")
    arguments = [argument for argument in sys.argv[1:] if argument not in flags]
    only_check = "--check" in sys.argv
    if len(arguments) < (3 if only_check else 4):
        sys.exit(__doc__)
    if only_check:
        return check(*arguments[:3])
    return change(*arguments[:4], make_default="--default" in sys.argv)


if __name__ == "__main__":
    sys.exit(main())
