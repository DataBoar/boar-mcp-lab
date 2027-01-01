# Lab

`e2e_real_boar.py` starts a real Data Boar on loopback with a random API key, scans two synthetic
files in a temporary directory and checks the key, the session scope and the returned fields.

```bash
DATA_BOAR_REPO=/path/to/data-boar ./scripts/check-all.sh
```

The Data Boar checkout needs its `.venv` and is only read. Never put real personal data here.
