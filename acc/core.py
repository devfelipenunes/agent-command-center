from dataclasses import dataclass, field
import unicodedata


def norm(text: str) -> str:
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD', text.casefold()) if not unicodedata.combining(c)).split())


@dataclass(frozen=True)
class Capability:
    id: str
    label: str
    effect: str = 'unknown'  # trusted host classification, not remote annotations
    aliases: tuple[str, ...] = ()


@dataclass(frozen=True)
class Entity:
    id: str
    label: str
    aliases: tuple[str, ...] = ()
    priorities: tuple[str, ...] = ()  # ordered capability IDs, provided by trusted host


@dataclass(frozen=True)
class Provider:
    id: str
    label: str
    entities: tuple[Entity, ...]
    capabilities: tuple[Capability, ...]
    aliases: tuple[str, ...] = ()


@dataclass(frozen=True)
class Option:
    kind: str
    id: str
    label: str
    effect: str = 'read'


@dataclass(frozen=True)
class Menu:
    provider: str = ''
    entity: str = ''
    options: tuple[Option, ...] = ()


@dataclass(frozen=True)
class Result:
    kind: str
    menu: Menu | None = None
    provider: str = ''
    entity: str = ''
    action: str = ''
    message: str = ''


def resolve(query, items):
    q = norm(query)
    if not q:
        return []
    def names(x): return tuple(norm(n) for n in (x.id, x.label, *x.aliases))
    exact = [x for x in items if q in names(x)]
    return exact or [x for x in items if any(n.startswith(q) for n in names(x))]


@dataclass
class Router:
    providers: tuple[Provider, ...]
    current: Menu | None = field(default=None, init=False)

    def show(self, provider='', entity=''):
        if not provider:
            options = tuple(Option('provider', p.id, p.label) for p in self.providers)
        else:
            p = next((p for p in self.providers if p.id == provider), None)
            if not p:
                return self.error('Provider unavailable; refresh workspace.')
            if not entity:
                options = tuple(Option('entity', e.id, e.label) for e in p.entities)
            else:
                e = next((e for e in p.entities if e.id == entity), None)
                if not e:
                    return self.error('Entity unavailable; refresh provider.')
                rank = {a: i for i, a in enumerate(e.priorities)}
                caps = sorted(p.capabilities, key=lambda c: (rank.get(c.id, len(rank)), c.id))
                options = tuple(Option('action', c.id, c.label, c.effect) for c in caps)
        self.current = Menu(provider, entity, options)
        return Result('menu', self.current)

    def error(self, message):
        return Result('error', message=message)

    def plan(self, provider, entity, action):
        p = next((p for p in self.providers if p.id == provider), None)
        if not p or not any(e.id == entity for e in p.entities):
            return self.error('Selection expired; refresh menu.')
        c = next((c for c in p.capabilities if c.id == action), None)
        if not c:
            return self.error('Action no longer available; refresh menu.')
        if c.effect not in ('read', 'write'):
            return self.error('Unknown effect: action blocked.')
        return Result('read-plan' if c.effect == 'read' else 'review-required', provider=provider, entity=entity, action=action)

    def handle(self, command):
        q = norm(command)
        if q in ('acc', 'workspace'):
            return self.show()
        if q in ('menu', '0', 'back', 'voltar'):
            m = self.current
            if not m:
                return self.error('No active menu; enter Workspace.')
            if q == 'menu':
                return Result('menu', m)  # preserve the displayed number binding
            return self.show(m.provider if m.entity else '')
        if q.isascii() and q.isdecimal():
            if not self.current:
                return Result('unhandled', message='No active menu.')
            m = self.current
            # Limit conversions of malformed long numeric input.
            if len(q) > 9 or not 1 <= int(q) <= len(m.options):
                return self.error('Invalid menu number.')
            opt = m.options[int(q)-1]
            if opt.kind == 'provider': return self.show(opt.id)
            if opt.kind == 'entity': return self.show(m.provider, opt.id)
            return self.plan(m.provider, m.entity, opt.id)
        # Longest exact provider prefix, avoiding partial provider names.
        matches = []
        for p in self.providers:
            for name in (p.id, p.label, *p.aliases):
                key = norm(name)
                if q == key or q.startswith(key+' '):
                    matches.append((len(key), p, q[len(key):].strip()))
        if not matches:
            return Result('unhandled', message='No available provider matches.')
        width = max(x[0] for x in matches)
        choices = {x[1].id: (x[1], x[2]) for x in matches if x[0] == width}
        if len(choices) != 1:
            return self.error('Ambiguous provider.')
        p, rest = next(iter(choices.values()))
        if not rest:
            return self.show(p.id)
        exact_entities = [e for e in p.entities if rest in tuple(norm(n) for n in (e.id, e.label, *e.aliases))]
        if len(exact_entities) == 1:
            return self.show(p.id, exact_entities[0].id)
        if len(exact_entities) > 1:
            return self.error('Ambiguous entity: '+', '.join(e.label for e in exact_entities))
        # Resolve all possible entity/action boundaries; refuse ambiguity.
        pairs = set()
        tokens = rest.split()
        for i in range(1, len(tokens)):
            es = resolve(' '.join(tokens[:i]), p.entities)
            cs = resolve(' '.join(tokens[i:]), p.capabilities)
            for e in es:
                for c in cs:
                    pairs.add((e.id,c.id))
        if len(pairs) == 1:
            e,c = next(iter(pairs))
            return self.plan(p.id,e,c)
        if len(pairs) > 1:
            return self.error('Ambiguous entity/action; choose from menu.')
        es = resolve(rest, p.entities)
        if len(es) == 1:
            return self.show(p.id,es[0].id)
        return self.error('Ambiguous entity: '+', '.join(e.label for e in es) if es else 'No accessible entity matches.')
