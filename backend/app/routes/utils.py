from sqlalchemy.inspection import inspect

def to_dict(obj):
    if obj is None:
        return None
    mapper = inspect(obj)
    data = {c.key: getattr(obj, c.key) for c in mapper.mapper.column_attrs}
    # Convert bytes (BLOB) to hex string for JSON compatibility
    for k, v in list(data.items()):
        if isinstance(v, (bytes, bytearray)):
            data[k] = v.hex()
    return data

def list_to_dict(items):
    return [to_dict(i) for i in items]
