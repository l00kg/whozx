# whozx

`whozx` is a CLI tool that queries DNS and RDAP data for one domain and outputs either a Rich text report or structured JSON.

## Requirements

- Python 3.14+
- `typer`, `rich`, `pydantic`, `dnspython`, `tld`

## Quick start

```bash
cd /whozx
uv sync --extra dev
python main.py example.com
```

## Usage

```bash
python main.py <domain>
python main.py <domain> --json
python main.py -r <ip-or-hostname>[:port] <domain>
python main.py <domain> --retry 2 --retry-delay 0.5
echo "example.com" | python main.py
```

## Behavior highlights

- Accepts command argument or stdin (argument takes precedence).
- Extracts registrable domain for subdomain input.
- Returns partial results when one source fails.
- Uses explicit missing-value placeholders in text mode.
- JSON output contains `domain`, `resolver`, `dns`, and `rdap` sections.
- Supports DNS resolver override with `-r [ip/hostname][:port]`.
- Returns exit code `0` when at least one data source succeeds; otherwise `1`.
