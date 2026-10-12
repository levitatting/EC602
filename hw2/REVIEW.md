# Review of lsp_gen.py

Line numbers refer to the unchanged original `lsp_gen.py`. Test names below
are functions in `tests/test_lsp.py`; requirements refer to `SPEC.md`.

## Defects

1. **D1: Visible names are hidden (line 38).** The default listing omits
   `notes.txt` because the filter rejects any dot. Section 3 hides only names
   beginning with a dot. Test: `test_04_dot_in_middle_is_not_hidden`.
2. **D2: `-a` omits dot entries (lines 31–40).** Only names returned by
   `os.listdir()` are included, so `.` and `..` are absent. Sections 2–3
   require both. Tests: `test_03_all_option`, `test_20_all_long_format`.
3. **D3: Sorting ignores case (line 43).** Lowercasing the sort key places
   `apple` before `Banana`. Section 3 requires code point order, placing
   `Banana` first. Test: `test_01_default_lists_visible_entries_in_code_point_order`.
4. **D4: `-r` does not reverse (line 47).** The reversed slice is discarded,
   leaving the listing unchanged. Section 3 requires reversal after filtering
   and sorting. Tests: `test_05_reverse_order`, `test_06_all_reverse_order`.
5. **D5: Sizes use integer KiB (line 67).** A five-byte file displays size
   zero because its size is divided by 1024. Section 4 requires bytes, in a
   right-aligned eight-character field that widens when necessary. Tests:
   `test_10_file_as_argument`, `test_23_size_counts_bytes`, `test_24_size_field_widens`.
6. **D6: Errors go to stdout (line 108).** A missing path prints its
   diagnostic on stdout and leaves stderr empty. Section 5 requires the
   diagnostic on stderr and empty stdout. Test: `test_09_missing_path_is_reported_on_stderr`.
7. **D7: Error reasons are fabricated (line 108).** `apple/child` reports
   `No such file or directory` although the actual OS reason is
   `Not a directory`; denied directories also get the missing-path reason.
   Section 5 requires the raised `OSError.strerror`. Tests:
   `test_18_error_uses_os_reason`, `test_25_unreadable_directory`.
8. **D8: Filesystem errors report success (line 109).** A missing path exits
   with status 0. Section 5 requires status 1. The status assertion in
   `test_09_missing_path_is_reported_on_stderr` also checks this independent
   defect; its stdout assertion fails first in the original program.
9. **D9: Forbidden `-h` is accepted (lines 75–78).** Default argparse help
   prints usage and exits successfully for `-h`. Sections 2 and 5 require
   rejecting it with status 2, while retaining successful `--help`. Tests:
   `test_17_unsupported_options`, `test_15_help`.
10. **D10: Long-format read failures escape the handler (lines 99–109,
    122; stat at 63).** A readable directory without search permission lists
    names, but its entry's stat raises `PermissionError` and prints a traceback.
    Sections 4–5 require a single OS-error diagnostic and empty stdout.
    Test: `test_27_long_metadata_permission_error`. Format all lines inside
    the error boundary before printing, so later failures cannot leave partial
    output.

## Things to change

1. **T1 (line 19):** Replace the mutable default `options=[]` with an
   immutable default. No present state contamination is demonstrated: the
   function does not mutate options. This prevents accidental future sharing.
2. **T2 (lines 36–38, 91–95, 112, 115–116):** Iterate over entries directly
   and use boolean flags directly. Remove the redundant empty-list branch;
   iteration already handles emptiness. These changes reduce needless logic.
3. **T3 (line 106):** Catch `OSError` rather than using bare `except`.
   Filesystem failures need the specified diagnostic; unrelated programming
   errors and interrupts should not be mislabeled as missing paths.
4. **T4 (lines 63/67, 100/105/118):** Reuse stat metadata for size and
   classify PATH once. Repeated queries waste work and can observe inconsistent
   filesystem state; direct initial stat also preserves its OS error.
5. **T5 (line 127):** Add the Part 3 `__main__` guard, with main returning
   explicit success/error statuses. Import currently parses the caller's
   arguments and runs a listing. Verify silent import independently of CLI tests.
6. **T6 (affected comments, docstrings and option help):** Update descriptions
   with the fixes, including code point sorting and `-a`'s dot entries. Accurate
   documentation should explain the behavior and the error-output boundary.

## Recommendation

Do not accept the original program. Before acceptance, fix D1–D10 while
preserving argparse and the existing function structure, address T1–T6,
pass the specification-based CLI suite, and independently verify import
without output or argument parsing. Keep the original unchanged for review;
make the focused corrections in `lsp.py` using only the standard library.
