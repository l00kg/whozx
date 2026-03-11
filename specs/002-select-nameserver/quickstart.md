# Quickstart: User-Selected DNS Server

## Prerequisites

- Python 3.14+
- Development dependencies installed with `uv sync --extra dev`

## Run the existing default flow

```bash
cd /whozx
python main.py example.com
```

## Query through a specific DNS resolver

```bash
cd /whozx
python main.py -r 8.8.8.8 example.com
python main.py -r google.dns example.com
python main.py -r 1.1.1.1:5353 example.com
# Installed script form (equivalent):
whozx -r 8.8.8.8 example.com
```

## Inspect structured output

```bash
cd /whozx
python main.py -r 8.8.8.8 example.com --json
```

## Expected behavior to verify

- Omitting `-r` keeps the current default resolver behavior.
- Providing `-r` changes only DNS lookups, not RDAP.
- A malformed `-r` value fails fast with validation feedback.
- An unreachable resolver keeps RDAP output when available and reports DNS failures explicitly.
