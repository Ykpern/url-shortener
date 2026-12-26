# URL Shortener API

[![Tests](https://github.com/Ykpern/url-shortener/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/url-shortener/actions/workflows/tests.yml)

A short-link service needs stable storage and clear URL validation. This local implementation demonstrates both creation and resolution rather than relying on external shortening services.

## How it works

The SQLite store associates valid HTTP(S) URLs with random codes under a uniqueness constraint, and its HTTP handler can redirect matching codes. The canonicalizer independently normalizes scheme, host, default port and fragment removal and groups equivalent inputs.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/url-shortener.git
cd url-shortener
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

### Standalone domain tool

The actual short-link handler is separate from the scenario workbench. Run it in a separate terminal with a local SQLite database; POST a sample text URL to `/urls`. The demo does not fetch the destination.

```sh
python link_store.py --port 8080 --db urls.db
```

## Input and sample results

`urls` contains full URL strings for local validation; the scenario does not visit their destinations.

| Field | Shape in the fixture |
| --- | --- |
| `urls` | array (4 items; string) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "urls": [
    "https://example.org",
    "https://example.org",
    "http://example.net",
    "file:///tmp/x"
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `unique` | Unique stored URL count | `2` |
| `persisted` | Persistence verification | `true` |
| `engineering_analysis.deduplicated` | Aliases grouped by canonical form | `1` |

The `engineering_analysis` section comes from `url_canonicalizer.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Provide a duplicate URL and one invalid scheme; compare validation and canonical groups.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`link_store.py`](link_store.py) | Validate and persist link records. |
| [`link_lifecycle.py`](link_lifecycle.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`url_canonicalizer.py`](url_canonicalizer.py) | Canonicalize and count aliases. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Storage round trip, duplicate reuse, rejected schemes and a real local HTTP POST.

The scenario and `url_canonicalizer.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_url_canonicalizer.py`](test_url_canonicalizer.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['deduplicated'], 1)
self.assertEqual(len(report['invalid']), 1)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_link_store.py
python test_link_lifecycle.py
python test_server.py
python test_url_canonicalizer.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The service has no abuse controls, authentication, analytics service or public deployment. Canonicalization is a demonstration and does not guarantee semantic URL equivalence.

A natural next step would be to add authentication, spam controls, expiration, structured errors and deployment hardening.
