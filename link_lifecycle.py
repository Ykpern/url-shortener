"""Create a persistent URL catalog, simulate redirect lookups, deduplicate URLs, reject invalid schemes, and audit the resulting short-code registry."""
from link_store import Store
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import ExitStack

def base_run(data):
    with TemporaryDirectory() as d, ExitStack() as resources:
        p = Path(d) / 'urls.db'
        store = Store(p)
        resources.callback(store.db.close)
        created = []
        invalid = []
        for url in data['urls']:
            try:
                code = store.add(url)
                created.append({'url': url, 'code': code})
            except (ValueError, TypeError) as exc:
                invalid.append({'url': url, 'error': str(exc)})
        reopened = Store(p)
        resources.callback(reopened.db.close)
        redirects = [{'code': r['code'], 'destination': reopened.get(r['code'])} for r in created]
        return {'created': created, 'invalid': invalid, 'redirects': redirects, 'unique': len({r['code'] for r in created}), 'persisted': all((r['destination'] == c['url'] for r, c in zip(redirects, created)))}


from url_canonicalizer import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
