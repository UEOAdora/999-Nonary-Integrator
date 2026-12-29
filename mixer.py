"""Install the title mixer and scale only scripted PlaySE, SetVolSE, PlayBGM and SetVolumeBGM."""

import struct
from pathlib import Path

BASE = 0x023AF000


def branch(src, dst, link=False):
    assert (dst - src) % 4 == 0 and abs(dst - src) < 1 << 25
    return (0xEB000000 if link else 0xEA000000) | (((dst - src - 8) // 4) & 0xFFFFFF)


def install(r, levels, chart):
    us = r.idCode == b"BSKE"
    ar = r.loadArm9()
    section = ar.sections[0]
    arm = bytearray(section.data)
    code = bytearray(0x100) + bytearray(
        Path(__file__).with_name("mixer.arm").read_bytes()
    )
    assert len(code) < 4096 and code[256:260] == bytes.fromhex("000051e3")
    code.extend(bytes(4096 - len(code)))
    code[240:244] = bytes([levels[0], levels[1] // 10, levels[2] // 10, us])

    def read(i):
        return struct.unpack_from("<I", arm, i)[0]

    def hook(i, expected, off, words):
        if read(i) != expected:
            raise ValueError(f"Unsupported mixer site / 音量控制程序版本不匹配 {i:x}")
        struct.pack_into("<I", arm, i, branch(section.ramAddress + i, BASE + off))
        struct.pack_into("<" + "I" * len(words), code, off, *words)

    title = 0x2DD70 if us else 0x2F350
    old = read(title)
    dest = section.ramAddress + title + 4
    if chart:
        assert old >> 24 == 0xEA
        dest += 4 + 4 * (old & 0xFFFFFF)
        assert 0x23B0000 <= dest < 0x23B3900
    else:
        assert old == 0xE3570000
    hook(
        title,
        old,
        0,
        [
            0xE92D500F,
            branch(BASE + 4, BASE + 0x200, True),
            0xE8BD500F,
            0xE3570000,
            branch(BASE + 16, dest),
        ],
    )
    # Reproduce each STR with a scaled argument. Preserve all live registers,
    # including the input volume and the timing of fades.
    sites = (
        (
            (0x28460, 0xE58D829C),
            (0x28E20, 0xE58D827C),
            (0x28F04, 0xE58D7274),
            (0x28588, 0xE58D5294),
        )
        if us
        else (
            (0x2963C, 0xE58D4298),
            (0x2A028, 0xE58D4278),
            (0x2A148, 0xE58D4270),
            (0x2975C, 0xE58D4290),
        )
    )
    for j, (i, old) in enumerate(sites):
        off = 32 + j * 48
        hook(
            i,
            old,
            off,
            [
                0xE92D500F,
                0xE1A00000 | ((old >> 12) & 15),
                0xE3A01000 + int(j in (1, 2)),
                branch(BASE + off + 12, BASE + 0x100, True),
                0xE58D0000 + (old & 4095) + 24,
                0xE8BD500F,
                branch(BASE + off + 24, section.ramAddress + i + 4),
            ],
        )
    # Tail-call the pad filter with the original r0 and r2.
    key = 0x2128 if us else 0x21AC
    if read(key) != 0xE1C020B0 or read(key+4) != 0xE12FFF1E:
        raise ValueError("Unsupported input routine")
    struct.pack_into("<I",arm,key,branch(section.ramAddress+key,BASE+0xf20))
    section.data = arm
    ar.sections.append(ar.Section(code, BASE, 0))
    r.arm9 = ar.save(compress=False)
