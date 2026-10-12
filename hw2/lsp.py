#!/usr/bin/env python3
"""
lsp.py - A simple Python implementation of the ls command.

This script lists the contents of a directory, similar to the Unix `ls`
command. It supports the -a, -l and -r options as described in SPEC.md.

Usage:
    python lsp.py [-a] [-l] [-r] [PATH]
"""

import argparse
import os
import stat
import sys
import time


def get_entries(path, options=()):
    """
    Get the list of entries in the given directory.

    Args:
        path: The directory path to list.
        options: A sequence of enabled option flags.

    Returns:
        A sorted list of entry names.
    """
    # Get all entries in the directory
    entries = os.listdir(path)

    # Filter out hidden files unless -a is specified
    show_all = "a" in options
    result = []
    for entry in entries:
        if not show_all and entry.startswith("."):
            continue
        result.append(entry)
    if show_all:
        result.extend([".", ".."])

    # Use the code point order required by SPEC.md.
    result.sort()

    # Reverse the order if -r is specified
    if "r" in options:
        result.reverse()

    return result


def format_long(path, name):
    """
    Format a single entry in long format (like ls -l).

    Args:
        path: The full path to the entry.
        name: The display name of the entry.

    Returns:
        A formatted string with mode, size, modification time and name.
    """
    info = os.stat(path)
    # Get the permission string (e.g. -rw-r--r--)
    mode = stat.filemode(info.st_mode)
    # Get the file size in bytes
    size = info.st_size
    # Format the modification time
    mtime = time.strftime("%Y-%m-%d %H:%M", time.localtime(info.st_mtime))
    return f"{mode} {size:8d} {mtime} {name}"


def main():
    """Main entry point for the lsp command."""
    parser = argparse.ArgumentParser(
        prog="lsp",
        description="List a directory, one entry per line.",
        add_help=False
    )
    parser.add_argument("--help", action="help",
                        help="show this help message and exit")
    parser.add_argument("path", nargs="?", default=".",
                        help="directory to list (default: current directory)")
    parser.add_argument("-a", action="store_true",
                        help="include hidden entries, . and ..")
    parser.add_argument("-l", action="store_true",
                        help="use long listing format")
    parser.add_argument("-r", action="store_true",
                        help="reverse the sort order")
    args = parser.parse_args()

    # Build the list of enabled options
    options = []
    if args.a:
        options.append("a")
    if args.l:
        options.append("l")
    if args.r:
        options.append("r")

    # Classify PATH once and preserve any operating system error.
    try:
        is_directory = stat.S_ISDIR(os.stat(args.path).st_mode)
        if is_directory:
            entries = get_entries(args.path, options)
        else:
            # It's a file, so just list it
            entries = [args.path]

        # Finish filesystem operations before printing, so errors leave stdout empty.
        lines = []
        for entry in entries:
            if "l" in options:
                full_path = os.path.join(args.path, entry) if is_directory else entry
                lines.append(format_long(full_path, entry))
            else:
                lines.append(entry)
    except OSError as error:
        print(f"lsp: {args.path}: {error.strerror}", file=sys.stderr)
        return 1

    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
