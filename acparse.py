"""Minimal AC3D (.ac) reader. Object loc/rot are relative to the parent."""
import shlex


class Obj:
    def __init__(self, kind):
        self.kind = kind
        self.name = ''
        self.tex = None
        self.loc = (0.0, 0.0, 0.0)
        self.rot = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
        self.verts = []
        self.surfs = []  # (flags, mat, [(vertex index, u, v)])
        self.kids = []

    def tris(self):
        return sum(max(0, len(r) - 2) for f, _, r in self.surfs if f & 0xF == 0)


def _words(line):
    if '"' not in line:
        return line.split()
    return shlex.split(line.replace('\\', '/'))


def load(path):
    with open(path, encoding='utf-8', errors='replace') as fh:
        lines = fh.read().split('\n')
    pos = 0
    materials = []

    def next_words():
        nonlocal pos
        while pos < len(lines):
            line = lines[pos].strip()
            pos += 1
            if line:
                return _words(line)
        return None

    def read_object(kind):
        nonlocal pos
        o = Obj(kind)
        while True:
            w = next_words()
            if w is None:
                return o
            key = w[0]
            if key == 'name':
                o.name = w[1] if len(w) > 1 else ''
            elif key == 'texture':
                o.tex = w[1]
            elif key == 'loc':
                o.loc = tuple(map(float, w[1:4]))
            elif key == 'rot':
                o.rot = tuple(map(float, w[1:10]))
            elif key == 'data':
                need, got = int(w[1]), 0
                while got < need and pos < len(lines):
                    got += len(lines[pos]) + 1
                    pos += 1
            elif key == 'numvert':
                for _ in range(int(w[1])):
                    o.verts.append(tuple(map(float, next_words()[:3])))
            elif key == 'numsurf':
                for _ in range(int(w[1])):
                    flags = int(next_words()[1], 0)
                    mat = 0
                    w2 = next_words()
                    if w2[0] == 'mat':
                        mat = int(w2[1])
                        w2 = next_words()
                    refs = []
                    for _ in range(int(w2[1])):
                        r = next_words()
                        refs.append((int(r[0]), float(r[1]), float(r[2])))
                    o.surfs.append((flags, mat, refs))
            elif key == 'kids':
                for _ in range(int(w[1])):
                    head = next_words()
                    o.kids.append(read_object(head[1]))
                return o

    roots = []
    while True:
        w = next_words()
        if w is None:
            break
        if w[0] == 'MATERIAL':
            materials.append(w[1:])
        elif w[0] == 'OBJECT':
            roots.append(read_object(w[1]))
    return materials, roots


def walk(roots, loc=(0.0, 0.0, 0.0), rot=None):
    """Yield (object, world vertices)."""
    identity = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)

    def apply(m, v):
        return (m[0] * v[0] + m[3] * v[1] + m[6] * v[2],
                m[1] * v[0] + m[4] * v[1] + m[7] * v[2],
                m[2] * v[0] + m[5] * v[1] + m[8] * v[2])

    def mul(a, b):
        cols = [apply(a, b[i:i + 3]) for i in (0, 3, 6)]
        return tuple(x for c in cols for x in c)

    stack = [(o, loc, rot or identity) for o in reversed(roots)]
    while stack:
        o, ploc, prot = stack.pop()
        off = apply(prot, o.loc)
        wloc = (ploc[0] + off[0], ploc[1] + off[1], ploc[2] + off[2])
        wrot = mul(prot, o.rot)
        verts = []
        for v in o.verts:
            r = apply(wrot, v)
            verts.append((r[0] + wloc[0], r[1] + wloc[1], r[2] + wloc[2]))
        yield o, verts
        for k in reversed(o.kids):
            stack.append((k, wloc, wrot))
