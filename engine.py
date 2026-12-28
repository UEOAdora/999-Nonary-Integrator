"""Offline 999 integrator. The US path never installs JP runtime hooks."""

import struct, hashlib, os, tempfile, sys
from pathlib import Path
import ndspy.rom, ndspy._common
import story, mixer
import resources as res
import sound_registry, silence_text_bleeps as bleeps
from voice_audio import split_voice_output, validate_se

VOICE_DEFAULT = 150
VOICE_MAX = 300


def hook(r, binary):
    us = r.idCode == b"BSKE"
    page, title, done = (
        (0x2051AB4, 0x202DD70, 0x202E0F8) if us else (0x2054C54, 0x202F350, 0x202F704)
    )
    code, size = binary
    target = 0x23B0000
    ar = r.loadArm9()
    a, t, d = ar.sections
    assert (
        a.ramAddress == 0x2000000
        and t.ramAddress == 0x1FF8000
        and len(t.data) == (2944 if us else 2912)
    )

    def branch(src, dest, opcode=0xEA):
        assert (dest - src) % 4 == 0 and abs(dest - src) < 1 << 25
        return (opcode << 24) | (((dest - src - 8) // 4) & 0xFFFFFF)

    def patch(where, old, dest):
        pos = where - a.ramAddress
        assert struct.unpack_from("<I", a.data, pos)[0] == old
        struct.pack_into("<I", a.data, pos, branch(where, dest))

    a.data = bytearray(a.data)
    i = (size + 3) & ~3
    entry = target + i
    j = entry + 16
    patch(page, 0xE92D40F8, entry)
    patch(title, 0xE3570000, j)
    # Dispatch custom page codes and intercept only the new-game action.
    struct.pack_into(
        "<17I",
        code,
        i,
        0xE3510A06,
        branch(entry + 4, target, 0xAA),
        0xE92D40F8,
        branch(entry + 12, page + 4),
        0xE3570000,
        branch(j + 4, title + 4, 0x1A),
        0xE3A01A06,
        branch(j + 12, target, 0xEB),
        0xE3500065,
        branch(j + 20, title + (4 if us else 8), 0x0A),
        0xE3500000,
        0x03A09001,
        branch(j + 32, done, 0x0A),
        0xE3A05000,
        0xE3A00001,
        (0xE58D000C if us else 0xE58D0010),
        branch(j + 48, done),
    )
    ar.sections.append(ar.Section(code, target, 0))
    r.arm9 = ar.save(compress=False)


def fingerprint(parsed):
    h = hashlib.sha256()

    def word(x):
        h.update(struct.pack("<I", x & 0xFFFFFFFF))

    word(len(parsed[1]))
    for _, ops in parsed[1]:
        lut = {addr: i for i, (addr, op) in enumerate(ops)}
        word(len(ops))
        for addr, b in ops:
            c = b[0]
            h.update(bytes([b[1] if c == 13 else c]))
            if c in (43, 44):
                h.update(bytes([1, b[1]]))
            elif c in (40, 47, 49, 51, 52) or c == 13 and b[1] == 241:
                h.update(bytes([2]))
            elif c in (46, 50):
                h.update(bytes([3]) + b[1:])
            elif c in (53, 54, 55):
                h.update(bytes([4]))
                word(lut[addr + 3 + struct.unpack_from("<h", b, 1)[0]])
            elif c == 13 and b[1] == 240:
                h.update(bytes([5]))
                word(sum((x & 127) << (7 * i) for i, x in enumerate(b[2:])))
            elif c == 13 and b[1] == 244:
                h.update(bytes([6, int(b[4:] != bytes(2))]))
            else:
                h.update(bytes([0]))
    return h.hexdigest()


def us_mapping(r):
    result = {}
    for rec in res.meta("us")["scripts"]:
        path = rec["path"]
        q = story.parse(bytes(r.getFileByName(path)))
        if (
            fingerprint(q)
            not in [
                rec["structural_sha256"],
                *rec.get("alternative_structural_sha256", []),
            ]
            or len(q[0]) != rec["set_text_count"]
        ):
            raise ValueError("US script mismatch / 海外版脚本结构不匹配 " + path)
        result[path] = {
            str(v["ordinal"]): v["symbol"]
            for v in rec["voices"]
            if not v.get("target_text_sha256")
            or hashlib.sha256(q[0][v["ordinal"]][1]).hexdigest()
            in v["target_text_sha256"]
        }
    return result


def read_rom(path):
    if not __debug__:
        raise ValueError("Python -O is not supported")
    with path.open("rb") as f:
        code = f.read(16)[12:16]
    if code == b"BSKJ":
        res.checkrom(path)
    elif code != b"BSKE":
        raise ValueError(f"Unsupported game / 不支持的游戏编号 {code!r}")
    if path.stat().st_size > 512 * 1024**2:
        raise ValueError("Input too large")
    r = ndspy.rom.NintendoDSRom.fromFile(str(path))
    if r.filenames.idOf("sound/se_v0000.se") is not None:
        raise ValueError("Already patched / 请使用未添加语音的镜像")
    return r, us_mapping(r) if code == b"BSKE" else res.meta("mapping")


def patch_scripts(r, mapping):
    for path, targets in mapping.items():
        b = bytes(r.getFileByName(path))
        new = story.build(b, targets)
        if story.parse(new)[0] != story.parse(b)[0]:
            raise ValueError("Dialogue mismatch " + path)
        r.setFileByName(path, new)


def install(r, stream):
    names = [f"SE_V{i:04d}" for i in range(len(res.IDS))]
    p = "etc/sound.dat"
    r.setFileByName(
        p,
        sound_registry.append_entries(
            bytes(r.getFileByName(p)), sound_registry.DEFAULT_SE_CATEGORY, names
        ),
    )
    p = "sound/se_sys.se"
    s = bytearray(r.getFileByName(p))
    bank = bleeps.parse_bank(bytes(s))
    for item in bank.routes:
        s[item.volume_value_offset] = 0
    assert bleeps.parse_bank(bytes(s)).state != "audible"
    r.setFileByName(p, s)
    entries = []
    for i, b in enumerate(stream):
        info = validate_se(b, names[i], res.IDS[i])
        b = split_voice_output(b, info)
        validate_se(b, names[i], res.IDS[i])
        entries.append(b)
    if len(entries) != len(names):
        raise ValueError("Voice count mismatch")
    sound = r.filenames.subfolder("sound")
    start = sound.firstID + len(sound.files)

    def shift(folder):
        for _, f in folder.folders:
            if f.firstID >= start:
                f.firstID += len(entries)
            shift(f)

    shift(r.filenames)
    r.files[start:start] = entries
    sound.files.extend(n.lower() + ".se" for n in names)
    r.sortedFileIds = list(range(len(r.files)))
    return start


def run(
    rom,
    out,
    pc=None,
    voice=None,
    lang="jp",
    chart="off",
    faces=False,
    font=None,
    log=print,
    alltest=False,
    mixed=False,
    voice_level=VOICE_DEFAULT,
    music_level=100,
    sfx_level=100,
):
    rom = Path(rom)
    out = Path(out)
    if out.suffix.lower() != ".nds" or out.exists():
        raise ValueError("Select a NEW .nds file / 输出必须是不存在的 .nds 文件")
    if lang not in ("en", "jp") or chart not in ("zh", "en", "off"):
        raise ValueError("Invalid option")
    levels = (voice_level, music_level, sfx_level)
    if voice_level not in range(0, VOICE_MAX + 1, 10) or any(v not in range(0, 101, 10) for v in levels[1:]):
        raise ValueError(f"Voice must be 0..{VOICE_MAX}, music and SFX 0..100 in steps of 10")
    log("Checking NDS / 检查镜像")
    r, mapping = read_rom(rom)
    jp = r.idCode == b"BSKJ"
    if not jp and chart != "off":
        if (
            hashlib.sha256(r.arm9).hexdigest()
            != "52ee921ec21c16d79ebced0aa0e3afa78c86b757fbd8f2ea2bff46a77e7d959f"
            or hashlib.sha256(r.getFileByName("etc/global.ini")).hexdigest()
            != "382d5bc1aa11c9a581c15aaeff333625962d60f586d95f76871f2970753315c2"
        ):
            raise ValueError(
                "Unknown overseas runtime. Choose Flowchart Off / 海外版程序不同，请关闭流程图。"
            )
    if alltest:
        if chart == "off":
            raise ValueError("AllTest requires flowchart / 请启用流程图")
        log(
            "AllTest - Development only. Collectibles may break. Use separate saves. / 仅建议开发使用，收集物可能异常，请使用独立存档。"
        )
    if mixed and faces:
        raise ValueError("Choose only one portrait mode")
    faces = faces or mixed
    if faces and chart == "off":
        raise ValueError("Portraits require flowchart / 启用头像需要流程图")
    if not voice or faces:
        if not pc:
            raise ValueError("PC game folder required / 请选择 PC 目录")
        pc = res.select_pc(pc)
        log("Checking PC / 校验 " + str(pc))
        res.checkpc(pc)
        with pc.open("rb") as f:
            index = res.bank.load_archive_voice_index(f)
            photos = list(res.heads(f, index, r, mixed)) if faces else None
    else:
        photos = None
    if not voice:
        log("PC audio / 正在准备配音，请稍候")
    log("Scripts / 整合对白 " + str(sum(map(len, mapping.values()))))
    patch_scripts(r, mapping)
    if jp:
        assert r.arm9[0x1418:0x141C] == bytes.fromhex("391402eb")
        arm = bytearray(r.arm9)
        arm[0x1418:0x141C] = bytes.fromhex("0000a0e3")
        r.arm9 = arm
    else:
        # US M40a exceeds the original 104 KiB. Redirect all script readers and
        # the address getter to 0x023b8000. Menu scratch uses the vacated slot.
        ar = r.loadArm9()
        section = ar.sections[0]
        arm = bytearray(section.data)

        def replace(i, expected, *words):
            if arm[i : i + len(words) * 4] != bytes.fromhex(expected):
                raise ValueError("Unsupported US loader / 海外版本脚本读取程序不匹配")
            struct.pack_into("<" + "I" * len(words), arm, i, *words)

        replace(0x13FC, "920302eb", 0xE3A00000)
        for i in (0x1AD54, 0x1AF9C, 0x1C244):
            replace(
                i,
                ("ff1f85e2" if i == 0x1AD54 else "ff1f84e2")
                + "0600a0e1011b81e21a2aa0e3",
                0xE3A0178E,
                0xE1A00006,
                0xE281190E,
                0xE3A02A1D,
            )
        replace(0x1C850, "ff0f8002010b8002", 0x03A0078E, 0x0280090E)
        section.data = arm
        r.arm9 = ar.save(compress=False)
    if chart != "off":
        hook(r, res.runtime(photos, chart, font, not jp, alltest))
        nodes = res.meta("ui")["nodes"]
        for stage in sorted(story.transform(r, "start", nodes)):
            story.transform(r, stage, nodes)
    mixer.install(r, levels, chart != "off")
    limit = 0x1A000 if jp else 0x1D000
    for path in mapping:
        if len(r.getFileByName(path)) > limit:
            raise ValueError("Script exceeds runtime capacity / 脚本过大 " + path)
    if voice:
        start = install(r, res.boost_pack(res.packs(Path(voice), lang)))
    else:
        start = install(
            r,
            res.pcm_bank(
                pc, index, lang, bytes(r.getFileByName("sound/se_a01b_wake.se")), log
            ),
        )
    log("Verifying / 检查文件表与校验值")
    b = r.save(updateDeviceCapacity=True)
    assert len(b) <= 512 * 1024**2 and len(b) <= 131072 << b[20]
    assert ndspy._common.crc16(b[:350]) == int.from_bytes(b[350:352], "little")
    pos = struct.unpack_from("<I", b, 72)[0]
    for i in range(start, start + len(res.IDS)):
        x, y = struct.unpack_from("<II", b, pos + 8 * i)
        assert b[x:y] == r.files[i]
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("xb") as dest:
        try:
            dest.write(b)
            dest.flush()
            os.fsync(dest.fileno())
        except BaseException:
            dest.close()
            out.unlink(missing_ok=True)
            raise
    log("OK " + str(out))
