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
