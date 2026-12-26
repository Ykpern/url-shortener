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
