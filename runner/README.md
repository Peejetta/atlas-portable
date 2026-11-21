# ATLAS runner

M1 includes strict configuration loading, the SQLite ledger, and atomic budget
reservations. Run the offline tests from this directory.

```sh
python -m pytest -q --disable-socket --basetemp=/workspace/atlas-repo/runner/.tmp_pytest -p no:cacheprovider
```

Before the first separately approved live test, PJ must set a hard credit limit
on the OpenRouter key in the provider dashboard. Section 6c of the MVP spec
also recommends disabling auto-reload and keeping a modest account balance.
