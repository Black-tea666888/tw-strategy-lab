# Test suite for TW Strategy Lab

Not deployed. `bash install.sh`, then `bash /tmp/runall.sh` (about 20 minutes, four tests at a time, prints `ALLDONE fail=N`; 0 means all passed).

- `suite/` browser tests, run in order by `tools/runall.sh`
- `tools/chk.sh` syntax check after an edit (seconds)
- `tools/cjk.py` lists Chinese text left in English mode (must print nothing)
- `tools/more.py` phone screenshots of every page to `/tmp/m_*.png`
- `tools/audit.py` accessibility, contrast and speed
- `tools/ver*`, `tools/nlt*` independent re-calculations and sentence-reading checks

Add a test for every new feature and raise the upper number in `runall.sh`.
