#!/usr/bin/env python3
"""Install Mergen Method into an existing project or an explicitly selected home."""
import argparse
from pathlib import Path
import sys


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False,
                                     epilog="Use --project PATH --help or --global --help for options.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--project", metavar="PATH", help="install a portable project snapshot")
    mode.add_argument("--global", dest="user", action="store_true", help="install for this user")
    if not args:
        parser.print_help()
        return 0
    project = any(a == "--project" or a.startswith("--project=") for a in args)
    if not project and "--global" not in args:
        parser.parse_args(args)  # help or invalid scope
    if project and "--global" in args:
        parser.error("select one installation scope")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent / "automation"))
    if project:
        from local_install import main as install
    else:
        args.remove("--global")
        from shared_install import main as install
    return install(args)


if __name__ == "__main__":
    raise SystemExit(main())
