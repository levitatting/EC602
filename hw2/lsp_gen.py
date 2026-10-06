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


def get_entries(path, options=[]):
    """
    Get the list of entries in the given directory.

    Args:
        path: The directory path to list.
        options: A list of enabled option flags.

    Returns:
        A sorted list of entry names.
    """
    # Get all entries in the directory
    entries = os.listdir(path)

    # Filter out hidden files unless -a is specified
    show_all = "a" in options
    result = []
    for i in range(len(entries)):
        entry = entries[i]
        if show_all == False and "." in entry:
            continue
        result.append(entry)

    # Sort the entries alphabetically
    result.sort(key=lambda s: s.lower())

    # Reverse the order if -r is specified
    if "r" in options:
        result[::-1]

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
    size = os.path.getsize(path) // 1024
    # Format the modification time
    mtime = time.strftime("%Y-%m-%d %H:%M", time.localtime(info.st_mtime))
    return f"{mode} {size:8d} {mtime} {name}"


def main():
    """Main entry point for the lsp command."""
    parser = argparse.ArgumentParser(
        prog="lsp",
        description="List a directory, one entry per line."
    )
    parser.add_argument("path", nargs="?", default=".",
                        help="directory to list (default: current directory)")
    parser.add_argument("-a", action="store_true",
                        help="include hidden entries")
    parser.add_argument("-l", action="store_true",
                        help="use long listing format")
    parser.add_argument("-r", action="store_true",
                        help="reverse the sort order")
    args = parser.parse_args()

    # Build the list of enabled options
    options = []
    if args.a == True:
        options.append("a")
    if args.l == True:
        options.append("l")
    if args.r == True:
        options.append("r")

    # Check if the path exists
    try:
        if os.path.isdir(args.path):
            entries = get_entries(args.path, options)
        else:
            # It's a file, so just list it
            entries = [args.path]
            os.stat(args.path)
    except:
        # Handle the case where the path does not exist
        print("lsp: " + args.path + ": No such file or directory")
        sys.exit(0)

    # Print the entries
    if len(entries) == 0:
        return

    for i in range(len(entries)):
        entry = entries[i]
        if "l" in options:
            if os.path.isdir(args.path):
                full_path = os.path.join(args.path, entry)
            else:
                full_path = entry
            print(format_long(full_path, entry))
        else:
            print(entry)


main()
