# URL Shortener API

A short-link service needs stable storage and clear URL validation. This local implementation demonstrates both creation and resolution rather than relying on external shortening services.

[![Tests](https://github.com/Ykpern/url-shortener/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/url-shortener/actions/workflows/tests.yml)

## Start with a reproducible request

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/url-shortener.git
cd url-shortener
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

### Direct domain commands

The actual short-link handler is separate from the scenario workbench. Run it in a separate terminal with a local SQLite database; POST a sample text URL to `/urls`. The demo does not fetch the destination.

```sh
python link_store.py --port 8080 --db urls.db
```

## Storage identity versus URL equivalence

The SQLite store associates valid HTTP(S) URLs with random codes under a uniqueness constraint, and its HTTP handler can redirect matching codes. The canonicalizer independently normalizes scheme, host, default port and fragment removal and groups equivalent inputs.

The store maps accepted URLs to unique codes; the canonical analysis separately compares normalized components. URL normalization has limits, especially when paths and query parameters have application-specific semantics.

### URL canonicalization and alias grouping

The normalization branch groups supplied URL strings and never visits them; SQLite code creation and redirect lookup are part of the separate core workflow.

```mermaid
flowchart TD
    START["Start URL grouping"] --> A
    A["Input URL string"] --> B["Parse scheme, host, port and components"]
    B --> C{"HTTP(S), host present and no credentials?"}
    C -->|No| X["Record invalid URL"]
    C -->|Yes| D["Lowercase scheme and host"]
    D --> E{"Default scheme port?"}
    E -->|Yes| F["Omit port"]
    E -->|No| G["Retain nondefault explicit port"]
    F --> H["Normalize empty path and remove fragment"]
    G --> H
    H --> I["Group under canonical URL"]
    I --> J{"More URLs?"}
    X --> J
    J -->|Yes| A
    J -->|No| K["Report alias groups and deduplication count"]
```

## Repeated links and invalid schemes

The fixture contains repeated `https://example.org`, another HTTP link and a file URL. Two distinct valid entries persist, and the canonicalization experiment reports one duplicate.

`urls` contains full URL strings for local validation; the scenario does not visit their destinations.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `urls`: array (4 items; string).

- Unique stored URL count: `2` (`unique`)
- Persistence verification: `true` (`persisted`)
- Aliases grouped by canonical form: `1` (`engineering_analysis.deduplicated`)

## Local service and batch requests

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

## Regression and integration checks

Core checks: Storage round trip, duplicate reuse, rejected schemes and a real local HTTP POST.

[`test_url_canonicalizer.py`](test_url_canonicalizer.py) checks the sample invariants, including:

```python
self.assertEqual(report['deduplicated'], 1)
self.assertEqual(len(report['invalid']), 1)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_link_store.py
python test_link_lifecycle.py
python test_server.py
python test_url_canonicalizer.py
python test_client.py
python test_batch_runner.py
```

## Implementation entry points

- [`link_store.py`](link_store.py) — Validate and persist link records. Code: `Store`, `make_handler`.
- [`link_lifecycle.py`](link_lifecycle.py) — Creation and redirect report (scenario orchestration). Code: `base_run`, `run`.
- [`url_canonicalizer.py`](url_canonicalizer.py) — Canonicalize and count aliases. Code: `canonicalize`, `analyze`.

## Exercise another request sequence

Provide a duplicate URL and one invalid scheme; compare validation and canonical groups.

## Deployment boundaries

The service has no abuse controls, authentication, analytics service or public deployment. Canonicalization is a demonstration and does not guarantee semantic URL equivalence.

Further work: Add authentication, spam controls, expiration, structured errors and deployment hardening.
