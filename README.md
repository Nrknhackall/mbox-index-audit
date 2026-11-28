# Mbox Index Audit

Audit a local mbox file for `From ` message separators and header/body boundaries. It reports malformed or missing headers with line numbers and does not alter the mailbox.

```powershell
python mbox_index_audit.py archive.mbox
```

Requires Python 3.10+ and the standard library only. Exit status is 0 when the structure passes, 1 when issues are found, and 2 when the file cannot be read.

Run tests with `python -m unittest discover -s tests -v`.
