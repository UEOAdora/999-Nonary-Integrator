import struct


def parse(b):
    u = lambda p: struct.unpack_from("<I", b, p)[0]
    s = lambda p: b[p : b.index(0, p)]

    def table(p):
        a = []
        while u(p):
            a.append(s(u(p)))
            p += 4
        return a

    name, t, n, st, et, gt = struct.unpack_from("<6I", b, u(4))
    strings = table(st)
    assert n == len(strings)
    funcs = []
    lines = []
    speaker = b""
    while u(t):
        i = u(t)
        ops = []
        funcs.append((s(u(t + 4)), ops))
        t += 8
        while True:
            a = i
            c = b[i]
            i += 1
            if c in (0x2B, 0x2C):
                i += 1
            elif c in (40, 46, 47, 49, 50, 51, 52, 53, 54, 55):
                if c in (40, 47):
                    v = strings[struct.unpack_from("<h", b, i)[0]]
                    if c == 40:
                        speaker = v
                    else:
                        lines.append((speaker, v))
                i += 2
            elif c == 13:
                sub = b[i]
                i += 1
                if sub == 240:
                    while b[i] >= 128:
                        i += 1
                    i += 1
                else:
                    i += {241: 2, 244: 4}[sub]
            else:
                assert 0 < c <= 48 or c == 69, (a, c)
            ops.append((a, b[a:i]))
            if c in (38, 69):
                break
    return lines, funcs, strings, table(et), table(gt), s(name)


def lef(n):
    out = bytearray()
    while n >= 128:
        out.append(n % 128 + 128)
        n >>= 7
    out.append(n)
    return out


def build(orig, targets, parsed=None):
    lines, funcs, ss, es, gs, name = parsed or parse(orig)
    b = bytearray(16)
    rel = [4, 8]
    off = []
    ordinal = 0

    def ptr(i):
        rel.append(len(b))
        b.extend(struct.pack("<I", i))

    def pad(k=4):
        b.extend(b"\xaa" * (-len(b) % k))

    def strings(seq):
        offs = []
        for s in seq:
            offs.append(len(b))
            b.extend(s + b"\0")
        return offs

    def table(seq):
        offsets = strings(seq)
        pad()
        t = len(b)
        for i in offsets:
            ptr(i)
        b.extend(bytes(4))
        return t

    def idx(s):
        if s not in ss:
            ss.append(s)
        return ss.index(s)

    def call(s, play):
        fun = b"PlaySE" if play else b"WaitSE"
        return (
            struct.pack(
                "<BBhhBBBhh",
                13,
                244,
                idx(b"?Sound"),
                idx(fun),
                35,
                13,
                244,
                idx(b":" + s.encode()),
                0,
            )
            + (b"\r\xf0" + lef(256 * 2048) + b"\r\xf0\0" if play else b"")
            + b"\x24\x27"
        )

    for fn, ops in funcs:
        off.append(len(b))
        jumps = []
        new = {}
        for i, op in ops:
            new[i] = len(b)
            if i != -1 and op[0] in (53, 54, 55):
                jumps.append((len(b), i + 3 + struct.unpack_from("<h", op, 1)[0]))
            if op[0] == 47:
                v = targets.get(str(ordinal))
                ordinal += 1
                if v:
                    op = call(v, True) + op + call(v, False)
            b.extend(op)
        for i, dest in jumps:
            struct.pack_into("<h", b, i + 1, new[dest] - i - 3)
    b.append(69)
    pad()
    st = table(ss)
    et = table(es)
    gt = table(gs)
    ns = strings([fn for fn, _ in funcs])
    pad()
    ft = len(b)
    for a, c in zip(off, ns):
        ptr(a)
        ptr(c)
    b.extend(bytes(8))
    sn = strings([name])[0]
    pad()
    root = len(b)
    ptr(sn)
    ptr(ft)
    b.extend(struct.pack("<I", len(ss)))
    ptr(st)
    ptr(et)
    ptr(gt)
    pad(16)
    struct.pack_into("<4sII", b, 0, b"SIR0", root, len(b))
    prev = 0
    for x in rel:
        d = x - prev
        prev = x
        for k in reversed(range(1, (d.bit_length() + 6) // 7)):
            b.append(128 | ((d >> (7 * k)) & 127))
        b.append(d & 127)
    b.append(0)
    pad(16)
    return bytes(b)


def d(b):
    return b.decode("cp932", "replace")


def desc(b, s):
    c = b[0]
    if c == 13:
        if b[1] == 244:
            return ".".join(d(s[i]) for i in struct.unpack_from("<hh", b, 2) if i)
        if b[1] == 240:
            return str(sum((x & 127) << (7 * i) for i, x in enumerate(b[2:])) / 2048)
    if c in (40, 47, 49, 51, 52):
        return "TXT" if c == 47 else d(s[int.from_bytes(b[1:], "little")])
    return {35: "(", 36: ")", 39: ";", 53: "jmp", 55: "ifnot"}.get(c, b.hex())


def mark(v):
    return struct.pack("<BH", 50, v)


def transform(r, stage, nodes):
    path = "scr/" + stage.lower() + ".fsb"
    orig = r.getFileByName(path)
    q = parse(orig)
    _, f, s, es, gs, _ = q
    o = f[0][1]
    l = [desc(b, s) for a, b in o]

    def ix(k):
        if k not in s:
            s.append(k)
        return s.index(k)

    def ref(k, z=b""):
        return b"\r\xf4" + struct.pack("<HH", ix(k), ix(z))

    def call(a, b, *args):
        return ref(b"?" + a, b) + b"#" + b"".join(args) + b"$'"

    def num(i):
        return b"\r\xf0" + lef(i * 2048)

    def eq(i):
        return ref(b"$DEBUG_SEL") + num(i) + b"\x1a"

    def reset():
        return ref(b"$DEBUG_SEL") + num(0) + b" '"

    def skip(z, c=53):
        return struct.pack("<Bh", c, len(z)) + z

    def lbl(i):
        return ("FLOW%02d" % i).encode()

    def dest(i):
        n = nodes[i].split("_")[0]
        if i == 53:
            return "M40a"
        if i == 44:
            return "PreB"
        if i in (34, 46, 52, 61):
            return {34: "Abad", 46: "Bbad", 52: "Ced1", 61: "Aed3"}[i]
        if n.endswith("d") and mid(i) and i != 58:
            return n[:-1] + "b"
        return n

    def mid(i):
        return i in (4, 16, 27, 35, 47, 58, 59, 34, 46, 52, 61) or "escape" in nodes[i]

    if stage == "start":
        return set(dest(i) for i in range(63))
        pass
    else:
        inserts = {}
        for i in range(63):
            if dest(i) != stage:
                continue
            pos = 2
            extra = b""
            if i in (4, 16, 27):
                pos = l.index("?System.AutoSave")
                extra = next(v for _, v in reversed(o[:pos]) if v[0] == 50)
                bg = next(
                    (
                        l[j + 3]
                        for j in reversed(range(pos))
                        if l[j] == "?BG.Picture"
                        and l[j + 2] == "0.0"
                        and l[j + 3].isascii()
                        and l[j + 3].startswith(":")
                    ),
                    ":bigstairB_020_00",
                )
                if i == 4:
                    bg = ":bigstairB_020_00"
                extra += call(
                    b"BG", b"Picture", num(0), ref(bg.encode()), num(0), num(0), num(0)
                ) + call(b"View", b"BrightIn", num(2), num(5), num(0))
            elif i == 47:
                pos = l.index("DEBUG_C31b_010_000")
            elif i == 35:
                pos = l.index("DEBUG_M40a_090_000")
            elif i == 58:
                pos = l.index("?System.MiniGame")
            elif i == 59:
                pos = l.index("DEBUG_Aed2_050")
            elif i in (34, 46, 52, 61):
                pos = max(
                    j for j in range(l.index("?Call.NovelEnd")) if o[j][1][0] == 52
                )
                if i == 52:
                    pos = l.index("DEBUG_Ced1_060_010")
            elif mid(i):
                pos = l.index("?System.CallScript") - 4
                assert l[pos] == "?System.AutoSave"
                extra = call(b"Call", b"SeekAWayOut")
            if not i:
                pos = 1120
            assert pos not in inserts
            inserts[pos] = (
                skip(b"4" + struct.pack("<H", ix(lbl(i))) + extra) if mid(i) else b""
            ) + mark(0x6100 + i)

        for pos, b in sorted(inserts.items(), reverse=True):
            o.insert(pos, (-1, b))
        if stage == "A01b":
            buf = b""
            for i in range(63):
                z = reset() + call(b"Call", b"NovelEnd") + mark(0x6200 + i)
                if i:
                    z += call(
                        b"System",
                        b"JumpScript",
                        ref(("~" + dest(i)).encode()),
                        ref(b":" + lbl(i)) if mid(i) else b"",
                    )
                buf += eq(101 + i) + skip(z, 55)
            o[36:1116] = [(o[36][0], buf)]

    result = bytes(build(orig, {}, q))
    check = parse(result)
    for _, ops2 in check[1]:
        addr = {i for i, _ in ops2}
        for a, b in ops2:
            if b[0] in (53, 54, 55):
                assert a + 3 + struct.unpack_from("<h", b, 1)[0] in addr
    r.setFileByName(path, result)
    return set(dest(i) for i in range(63))
