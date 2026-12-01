"""Steam VDF helpers (binary shortcuts.vdf + text KeyValues)."""
import struct
def rd(b, i):
    d = {}
    while True:
        t = b[i]; i += 1
        if t == 8: return d, i
        j = b.index(b'\0', i); k = b[i:j].decode('utf-8', 'replace'); i = j + 1
        if t == 0: v, i = rd(b, i)
        elif t == 1: j = b.index(b'\0', i); v = b[i:j].decode('utf-8', 'replace'); i = j + 1
        elif t == 2: v = struct.unpack('<i', b[i:i + 4])[0]; i += 4
        else: raise ValueError(t)
        d[k] = v
def wr(d):
    out = b''
    for k, v in d.items():
        kb = k.encode() + b'\0'
        if isinstance(v, dict): out += b'\x00' + kb + wr(v)
        elif isinstance(v, int): out += b'\x02' + kb + struct.pack('<i', v)
        else: out += b'\x01' + kb + str(v).encode() + b'\0'
    return out + b'\x08'
def tok(s):
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c in ' \t\r\n': i += 1
        elif s.startswith('//', i): i = s.index('\n', i) if '\n' in s[i:] else n
        elif c in '{}': yield c; i += 1
        elif c == '"':
            j = i + 1; out = []
            while s[j] != '"':
                if s[j] == '\\' and j + 1 < n: out.append(s[j:j + 2]); j += 2
                else: out.append(s[j]); j += 1
            yield ('s', ''.join(out)); i = j + 1
        else:
            j = i
            while j < n and s[j] not in ' \t\r\n{}"': j += 1
            yield ('s', s[i:j]); i = j
def parse(s):
    it = tok(s)
    def obj():
        d = {}
        for t in it:
            if t == '}': return d
            k = t[1]; v = next(it)
            d[k] = obj() if v == '{' else v[1]
        return d
    return obj()
def dump(d, ind=0):
    out = []
    for k, v in d.items():
        if isinstance(v, dict):
            out.append('\t' * ind + '"%s"\n' % k + '\t' * ind + '{\n' + dump(v, ind + 1) + '\t' * ind + '}\n')
        else:
            out.append('\t' * ind + '"%s"\t\t"%s"\n' % (k, v))
    return ''.join(out)
def path(d, *ks):
    for k in ks: d = d.setdefault(k, {})
    return d
