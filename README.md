# botasaurus-cli

Web scraping from the command line. Cloudflare bypass, anti-detect, JSON output.

Wraps [Botasaurus](https://github.com/omkarcloud/botasaurus) (4.7k ⭐) — the all-in-one framework to build undefeatable scrapers.

## Installation

```bash
pip install botasaurus
pip install botasaurus-cli
```

## Usage

```bash
# Check if a URL is accessible
botasaurus-cli check https://example.com

# Scrape a URL (returns title, status, length)
botasaurus-cli scrape https://example.com

# JSON output for scripting
botasaurus-cli scrape https://example.com --json
```

## Features

- **Cloudflare bypass** — Scrapes behind Cloudflare-protected pages
- **Anti-detect** — Browser-like HTTP requests that pass bot detection
- **JSON output** — `--json` flag for automation
- **Zero config** — Just provide a URL

## License

MIT — Copyright (c) 2025 Javier Leandro Arancibia
