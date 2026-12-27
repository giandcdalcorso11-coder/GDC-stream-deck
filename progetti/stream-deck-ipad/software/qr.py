"""Generatore minimo di codici QR (solo libreria standard): modalita' byte, correzione M, versioni 1-6 (fino a 106 caratteri).
Serve alla pagina di primo avvio per mostrare l'indirizzo del pannello da inquadrare con l'iPad."""

# versione -> (codewords di correzione per blocco, [(numero blocchi, codewords di dati per blocco)], posizioni degli allineamenti)
_VER = {1: (10, [(1, 16)], []), 2: (16, [(1, 28)], [6, 18]), 3: (26, [(1, 44)], [6, 22]),
        4: (18, [(2, 32)], [6, 26]), 5: (24, [(2, 43)], [6, 30]), 6: (16, [(4, 27)], [6, 34])}

_EXP = [0] * 512
_LOG = [0] * 256
_x = 1
for _i in range(255):
    _EXP[_i] = _x
    _LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _EXP[_i] = _EXP[_i - 255]


def _mul(a, b):
    return 0 if a == 0 or b == 0 else _EXP[_LOG[a] + _LOG[b]]


def _rs_ecc(data, n):
    gen = [1]
    for i in range(n):
        nxt = [0] * (len(gen) + 1)
        for j, c in enumerate(gen):
            nxt[j] ^= c
            nxt[j + 1] ^= _mul(c, _EXP[i])
        gen = nxt
    rem = [0] * n
    for b in data:
        f = b ^ rem[0]
        rem = rem[1:] + [0]
        for i in range(n):
            rem[i] ^= _mul(gen[i + 1], f)
    return rem


def _bits(data, version):
    cap = sum(n * d for n, d in _VER[version][1])
    bits = [0, 1, 0, 0]
    bits += [(len(data) >> i) & 1 for i in range(7, -1, -1)]
    for b in data:
        bits += [(b >> i) & 1 for i in range(7, -1, -1)]
    bits += [0] * min(4, cap * 8 - len(bits))
    while len(bits) % 8:
        bits.append(0)
    cw = [int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8)]
    pad = [0xEC, 0x11]
    while len(cw) < cap:
        cw.append(pad[(len(cw) - len(bits) // 8) % 2])
    return cw


def _interleave(cw, version):
    ecn, groups, _ = _VER[version]
    blocks, pos = [], 0
    for n, d in groups:
        for _ in range(n):
            blocks.append(cw[pos:pos + d])
            pos += d
    eccs = [_rs_ecc(b, ecn) for b in blocks]
    out = []
    for i in range(max(len(b) for b in blocks)):
        for b in blocks:
            if i < len(b):
                out.append(b[i])
    for i in range(ecn):
        for e in eccs:
            out.append(e[i])
    return out


def _format_bits(mask):
    data = (0 << 3) | mask          # livello M = 00
    rem = data
    for _ in range(10):
        rem = (rem << 1) ^ ((rem >> 9) * 0x537)
    return ((data << 10) | rem) ^ 0x5412


def _build(version, codewords, mask):
    size = 17 + 4 * version
    m = [[0] * size for _ in range(size)]
    fn = [[False] * size for _ in range(size)]

    def put(r, c, v):
        m[r][c] = 1 if v else 0
        fn[r][c] = True

    def finder(r0, c0):
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = r0 + dr, c0 + dc
                if 0 <= r < size and 0 <= c < size:
                    on = 0 <= dr <= 6 and 0 <= dc <= 6 and (dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4))
                    put(r, c, on)

    finder(0, 0)
    finder(0, size - 7)
    finder(size - 7, 0)
    for i in range(8, size - 8):
        put(6, i, i % 2 == 0)
        put(i, 6, i % 2 == 0)
    al = _VER[version][2]
    for r in al:
        for c in al:
            if fn[r][c]:
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    put(r + dr, c + dc, max(abs(dr), abs(dc)) != 1)
    fb = _format_bits(mask)
    bit = lambda i: (fb >> i) & 1
    for i in range(6):
        put(i, 8, bit(i))
    put(7, 8, bit(6))
    put(8, 8, bit(7))
    put(8, 7, bit(8))
    for i in range(9, 15):
        put(8, 14 - i, bit(i))
    for i in range(8):
        put(8, size - 1 - i, bit(i))
    for i in range(8, 15):
        put(size - 15 + i, 8, bit(i))
    put(size - 8, 8, 1)
    # dati
    bits = []
    for b in codewords:
        bits += [(b >> i) & 1 for i in range(7, -1, -1)]
    bits += [0] * (7 if version > 1 else 0)
    k, up, c = 0, True, size - 1
    while c > 0:
        if c == 6:
            c -= 1
        rows = range(size - 1, -1, -1) if up else range(size)
        for r in rows:
            for cc in (c, c - 1):
                if not fn[r][cc]:
                    v = bits[k] if k < len(bits) else 0
                    k += 1
                    inv = [(r + cc) % 2 == 0, r % 2 == 0, cc % 3 == 0, (r + cc) % 3 == 0, (r // 2 + cc // 3) % 2 == 0,
                           (r * cc) % 2 + (r * cc) % 3 == 0, ((r * cc) % 2 + (r * cc) % 3) % 2 == 0, ((r + cc) % 2 + (r * cc) % 3) % 2 == 0][mask]
                    m[r][cc] = v ^ (1 if inv else 0)
        up = not up
        c -= 2
    return m


def _penalty(m):
    n = len(m)
    p = 0
    for grid in (m, [list(col) for col in zip(*m)]):
        for row in grid:
            run = 1
            for i in range(1, n):
                if row[i] == row[i - 1]:
                    run += 1
                else:
                    if run >= 5:
                        p += run - 2
                    run = 1
            if run >= 5:
                p += run - 2
            s = "".join(map(str, row))
            p += 40 * (s.count("10111010000") + s.count("00001011101"))
    for r in range(n - 1):
        for c in range(n - 1):
            if m[r][c] == m[r][c + 1] == m[r + 1][c] == m[r + 1][c + 1]:
                p += 3
    dark = sum(map(sum, m))
    p += 10 * (abs(dark * 20 - n * n * 10) // (n * n))
    return p


def qr_matrix(text):
    data = text.encode("utf-8")
    for version in range(1, 7):
        if len(data) <= sum(n * d for n, d in _VER[version][1]) - 2:
            break
    else:
        raise ValueError("testo troppo lungo per il codice QR")
    cw = _interleave(_bits(data, version), version)
    return min((_build(version, cw, mk) for mk in range(8)), key=_penalty)


def qr_svg(text, border=4):
    m = qr_matrix(text)
    n = len(m) + 2 * border
    path = "".join("M%d,%dh1v1h-1z" % (c + border, r + border) for r, row in enumerate(m) for c, v in enumerate(row) if v)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" shape-rendering="crispEdges">'
            '<rect width="%d" height="%d" fill="#fff"/><path d="%s" fill="#000"/></svg>') % (n, n, n, n, path)
