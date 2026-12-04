# Dependency consistency

Command:

`python -m pip check`

Purpose: Verify that installed packages have no broken dependency requirements.

Result: Record the actual terminal output.

# Dependency snapshot

Command:

`python -m pip freeze > requirements/dev-freeze.txt`

Purpose: Record the exact versions of installed packages to support environment reproducibility.

Snapshot file: `requirements/dev-freeze.txt`

### Reinstallation

To recreate the environment from the snapshot:

`python -m pip install -r requirements/dev-freeze.txt`
