# URL Shortener API

A local HTTP API with SQLite persistence. POST /urls with a JSON URL creates a short code; GET /r/CODE returns a redirect. Only HTTP(S) URLs are accepted.

## Run

```sh
python app.py --port 8080
# In another terminal:
curl -X POST -H "Content-Type: application/json" -d '{"url":"https://example.org"}' http://127.0.0.1:8080/urls
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Local backend service

An HTTP handler validates URL creation requests; SQLite enforces unique URLs and stores random codes. Lookup returns an HTTP redirect.

## Data contract and behavior

POST /urls takes a JSON url; GET /r/CODE redirects to the stored HTTP(S) URL. Service binds only to localhost.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Storage round trip, duplicate reuse, rejected schemes and a real local HTTP POST.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add authentication, spam controls, expiration, structured errors and deployment hardening.

## Advanced workflow

Create a persistent URL catalog, simulate redirect lookups, deduplicate URLs, reject invalid schemes, and audit the resulting short-code registry.

The advanced workflow loads a structured scenario, executes the domain-specific pipeline, and returns a reproducible JSON report. It can be run independently of the original demonstration.

```sh
python workflow_cli.py --input examples/scenario.json --output report.json
python test_workflow.py
```

### Extended structure

| File | Responsibility |
|---|---|
| `workflow.py` | Domain-specific workflow and report logic |
| `workflow_cli.py` | JSON scenario validation, CLI and atomic report writing |
| `examples/scenario.json` | Reproducible input fixture |
| `test_workflow.py` | Functional behavior, direct execution, CLI integration and malformed input tests |

The scenario data is illustrative and can be changed locally. The original and extended test suites run independently in continuous integration.

## Interactive development workbench

Launch the local HTTP service to edit the scenario and view live execution results in a web interface.

    python dashboard_server.py --port 8000

Open http://127.0.0.1:8000. The interface loads the sample scenario, validates JSON and invokes the domain-specific workflow through the local API. Results can be exported as JSON. The service binds to loopback and is intended for local development.

### Local API

| Method | Endpoint | Response |
|---|---|---|
| GET | /api/info | Project metadata |
| GET | /api/scenario | Example input |
| POST | /api/run | Workflow execution report |

Integration verification: python test_dashboard.py. The test starts an isolated local HTTP server, loads the frontend and scenario, submits a real workflow request, and checks invalid request handling.

