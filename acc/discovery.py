"""Map discovered tool descriptors to explicitly trusted local rules; no execution."""
from .core import Capability


def discover(pages, approved):
    """pages: iterable of tools/list page dicts already fetched by an authorized host.
    approved: map exact tool name -> trusted Capability. Unknown tools remain hidden.
    No connection or network request is performed by this function.
    """
    pages = list(pages)
    if not pages or pages[-1].get('nextCursor'):
        raise ValueError('Incomplete discovery: host must finish pagination.')
    seen = set()
    result = []
    for page in pages:
        for tool in page['tools']:
            name = tool['name']
            if name in seen:
                raise ValueError('Duplicate discovered tool name.')
            seen.add(name)
            cap = approved.get(name)
            if cap and cap.effect in ('read', 'write'):
                result.append(cap)
    if len({c.id for c in result}) != len(result):
        raise ValueError('Duplicate capability ID.')
    return tuple(result)
