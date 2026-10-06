# Specification: `lsp`

EC602 Design by Software, Fall 2026. Homework 2.

This document is the specification that `lsp.py` was written from, and the one
your tests are written against. Where it disagrees with the real `ls`, this
document wins. It is also an example of the kind of document Homework 1 asked
you to write: every behavior has an exact format, every edge case has an
answer, and every test case says what to expect.

## 1. Name and synopsis

`lsp` lists the entries of a directory, one per line.

```
lsp [-a] [-l] [-r] [PATH]
```

`PATH` is optional. It names the directory to list. If it is omitted, the
current directory is listed.

## 2. Options

| option | effect |
|---|---|
| `-a` | include entries whose names begin with a dot, and the two entries `.` and `..` |
| `-l` | long format: one line per entry with mode, size, modification time and name (section 4) |
| `-r` | reverse the order of the entries |

The options may be combined in any order and may be given separately (`-a -l`)
or together (`-al`). Each option may be given more than once; repeating it has
no further effect. There are no long options (`--all`), and `-h` is not an
option of `lsp`: `--help` prints the usage message that `argparse` generates
and exits with status 0.

## 3. Which entries are listed, and in what order

Without `-a`, an entry is listed if its name does not begin with a dot. A dot
anywhere else in the name (`notes.txt`) does not hide it. With `-a`, every
entry is listed, and the two names `.` and `..` are listed as well, even though
`os.listdir()` does not return them.

Entries are sorted by name in *code point order*: the order Python's `sorted()`
gives for strings, which is the order of the Unicode code points, character by
character. In this order every capital letter sorts before every lowercase
letter, so `Banana` comes before `apple`, and `.` comes before `..`, which
comes before `.hidden`. (This is the order `ls` uses when `LC_ALL=C`. The
default `ls` on a Mac or on Linux uses a locale-dependent order that puts
`apple` before `Banana`. We chose code point order because it is the same on
every machine and can be stated in one sentence.)

With `-r`, the sorted list is reversed. `-r` applies after `-a`, so
`lsp -a -r` ends with `.hidden`, `..`, `.`.

If `PATH` is a file rather than a directory, `lsp` lists that one file: the
output is one line, containing `PATH` as it was given on the command line
(`lsp notes.txt` prints `notes.txt`; `lsp ./notes.txt` prints `./notes.txt`).
The `-a` and `-r` options have no effect in this case; `-l` does.

## 4. Output format

Without `-l`, each line is the entry's name followed by a newline. Names are
printed as `os.listdir()` returns them, with no quoting, no trailing `/` on
directories, and no columns.

With `-l`, each line has four fields separated by single spaces:

```
MODE SIZE DATE TIME NAME
```

- `MODE` is the ten-character permission string that `ls -l` prints, for
  example `-rw-r--r--` for an ordinary file or `drwxr-xr-x` for a directory.
  In Python this is `stat.filemode(os.stat(path).st_mode)`.
- `SIZE` is the size in bytes, `os.stat(path).st_size`, right-aligned in a
  field eight characters wide. A size that needs more than eight characters
  widens the field.
- `DATE TIME` is the modification time, `st_mtime`, in the local time zone,
  formatted as `YYYY-MM-DD HH:MM` (that is `%Y-%m-%d %H:%M` for
  `time.strftime`). Seconds are not shown.
- `NAME` is the name, as above.

Here is an example. A file `apple` containing the five bytes `hello`, mode
`0644`, modified at 2025-01-01 05:53 local time, lists as

```
-rw-r--r--        5 2025-01-01 05:53 apple
```

The size of a directory is whatever `st_size` reports for it, which differs
between operating systems and file systems. A test should not depend on it.

Symbolic links are out of scope. `lsp` follows them (it uses `os.stat`, not
`os.lstat`), and nothing about them is tested.

## 5. Standard error and exit status

If `PATH` does not exist, or exists but cannot be read, `lsp` prints one line
to standard error and exits with status 1. Nothing is printed to standard
output. The line is

```
lsp: PATH: REASON
```

where `PATH` is the argument as given and `REASON` is the operating system's
text for the error, `e.strerror` for the `OSError` that was raised. For a
missing path this is `No such file or directory`; for a directory that cannot
be read, `Permission denied`.

A command line that `argparse` rejects (an unknown option, or more than one
`PATH`) produces the usage message on standard error and exit status 2. This
is what `argparse` does without help.

In every other case the exit status is 0, including an empty directory, which
lists nothing and is not an error.

| situation | stdout | stderr | status |
|---|---|---|---|
| directory listed, with or without entries | the listing | nothing | 0 |
| `PATH` is a file | one line | nothing | 0 |
| `PATH` does not exist or cannot be read | nothing | `lsp: PATH: REASON` | 1 |
| bad command line | nothing | usage message | 2 |

## 6. Test cases

All cases run in a directory with these entries. Permissions are `0644` for the
files and `0755` for the directory. Every entry has the same modification time,
written below as `WHEN`; a test sets it with `os.utime` and computes `WHEN`
with `time.strftime("%Y-%m-%d %H:%M", time.localtime(stamp))`.

| name | kind | contents |
|---|---|---|
| `apple` | file | `hello` (5 bytes) |
| `Banana` | file | empty |
| `notes.txt` | file | `a\nb\n` (4 bytes) |
| `.hidden` | file | `x` |
| `sub` | directory | empty |

1. **Default listing.** Run `lsp`. Expect stdout `Banana`, `apple`, `notes.txt`,
   `sub`, one per line in that order; stderr empty; status 0.
2. **Directory argument.** Run `lsp sub`. Expect no output, status 0. Run
   `lsp .`. Expect the same output as case 1.
3. **`-a`.** Run `lsp -a`. Expect `.`, `..`, `.hidden`, `Banana`, `apple`,
   `notes.txt`, `sub`; status 0.
4. **A dot in the middle is not hidden.** Run `lsp`. Expect `notes.txt` in the
   output and `.hidden` not in it.
5. **`-r`.** Run `lsp -r`. Expect `sub`, `notes.txt`, `apple`, `Banana`.
6. **`-a -r`.** Run `lsp -a -r`. Expect `sub`, `notes.txt`, `apple`, `Banana`,
   `.hidden`, `..`, `.`.
7. **Long format, files.** Run `lsp -l`. Expect the first line to be
   `-rw-r--r--        0 WHEN Banana` and the second `-rw-r--r--        5 WHEN apple`;
   status 0.
8. **Long format, a directory.** Run `lsp -l`. Expect the fourth line to begin
   `drwxr-xr-x ` and end ` WHEN sub`.
9. **Missing path.** Run `lsp nope`. Expect stdout empty; stderr exactly
   `lsp: nope: No such file or directory` and a newline; status 1.
10. **A file as the argument.** Run `lsp apple`. Expect `apple`, status 0. Run
    `lsp -l apple`. Expect `-rw-r--r--        5 WHEN apple`.
11. **Empty directory.** Run `lsp sub`. Expect stdout empty, stderr empty,
    status 0.
12. **Bad option.** Run `lsp -z`. Expect stdout empty, the word `usage` in
    stderr, status 2.
