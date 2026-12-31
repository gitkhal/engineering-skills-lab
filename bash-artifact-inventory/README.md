# Build artifact inventory

An AI-assisted practice project for Bash, Linux command-line tooling and Python standard-library automation. It snapshots regular files into a deterministic SHA-256 manifest and checks a later directory against that manifest. This can catch accidental changes to build output before packaging or publishing.

## Requirements

Bash, Python 3.8+, and standard Linux utilities. No third-party Python packages.

## Quick start

From the repository root:

```bash
bash bash-artifact-inventory/demo.sh
```

The demo creates a temporary copy of the synthetic sample, verifies it, modifies one file, verifies the change is detected, then removes only its own temporary directory.

For a directory you choose:

```bash
bash bash-artifact-inventory/inventory.sh snapshot ./build > ./build-manifest.json
bash bash-artifact-inventory/inventory.sh verify ./build ./build-manifest.json
```

Store the manifest **outside** the inventoried directory. The program reads files and prints JSON; it never modifies or deletes files in the target.

| Exit code | Meaning |
| --- | --- |
| 0 | Snapshot succeeded or all file hashes match |
| 1 | Verification found added, removed, or modified files |
| 2 | Invalid arguments, manifest, or unreadable/unsupported input |

## Design

- Bash uses strict mode, quoted paths, argument forwarding, dependency checking, cleanup traps and exit-code handling.
- Python streams hashes in bounded chunks, uses sorted relative paths and deterministic JSON, validates the manifest format, and rejects symbolic links and nonregular files.
- Verification reports added, removed and changed files without altering the directory. Spaces, Unicode, and nested paths are supported.
- Empty directories, timestamps, permissions and ownership are not tracked. Run on stable, trusted local directories, not concurrently modified or adversarial trees. Hash comparison detects drift, but is not authentication; use a separately trusted or signed manifest when authenticity matters.

## Tests

```bash
bash -n bash-artifact-inventory/inventory.sh && bash -n bash-artifact-inventory/demo.sh
python3 -m unittest discover -s bash-artifact-inventory/tests -v
```

Eleven CLI integration tests cover deterministic output, SHA-256, unusual filenames, drift, invalid paths/schema, duplicate keys, symlinks, and read-only behavior. The included sample manifest can also be verified directly.
