"""Canonical URL normalization with explicit scheme and host validation."""

from urllib.parse import urlsplit,urlunsplit

def canonicalize(value):
    parts=urlsplit(value)
    if parts.scheme.lower() not in {"http","https"} or not parts.hostname or parts.username or parts.password:
        raise ValueError("Unsupported URL")
    host=parts.hostname.lower()
    port=parts.port
    if ":" in host: host="["+host+"]"
    if port is not None and (parts.scheme,port) not in {("http",80),("https",443)}: host+=f":{port}"
    return urlunsplit((parts.scheme.lower(),host,parts.path or "/",parts.query,""))

def analyze(data):
    groups={}; invalid=[]
    for value in data["urls"]:
        try: groups.setdefault(canonicalize(value),[]).append(value)
        except ValueError: invalid.append(value)
    return {"groups":[{"canonical":key,"aliases":len(values)} for key,values in sorted(groups.items())],
            "invalid":invalid,"deduplicated":sum(len(x)-1 for x in groups.values())}
