"""Shared numeric coercion helpers."""

def _to_float(value, default=0.0):
    try:
        if value is None or (isinstance(value, str) and not value.strip()):
            return default
        f = float(value)
        return f if f == f else default
    except (ValueError, TypeError):
        return default
