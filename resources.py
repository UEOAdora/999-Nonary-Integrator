"""File selection and local resource loading. No game files are written here."""

from pathlib import Path
import os, struct, io, json, hashlib
from PIL import Image, ImageFont, ImageDraw
import build_voice_bank as bank
from pc_archive_manifest import crypt
import numpy as np

ROOT = Path(__file__).resolve().parent


def meta(n):
    return json.loads((ROOT / (n + ".json")).read_text(encoding="utf8"))


IDS = meta("ids")
PC_SIZE = 2659212416
PC_SHA = "3e9685e65956d4fa3e6f1832a3ca4e25df84d1e4ee16441df7eebb6b57e73691"
ROM_SHA = "d23f172225418428be1addd01a27fda7ff27c8a0678fc8c9fb36d851e881a1cb"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def checkrom(path):
    with path.open("rb") as f:
        h = f.read(16)
    code = h[12:16].decode("ascii", "replace")
    if code != "BSKJ":
        raise ValueError("Unsupported ID / 游戏代码 " + repr(code) + "")
    if path.stat().st_size != 131187776 or digest(path) != ROM_SHA:
        raise ValueError(
            "ACG base required / BSKJ 镜像版本不匹配。需要未加语音、未加流程图的 ACG 汉化底本。"
        )
    return code


def find_pc(folder):
    root = Path(folder).expanduser()
    if root.is_file():
        return [root] if root.name.casefold() == "ze1_data.bin" else []
    if not root.is_dir():
        raise ValueError(
            "Select an existing PC folder / 请选择存在的 PC 游戏目录或 ze1_data.bin 文件。"
        )
    found = []
    errors = []
    for parent, dirs, files in os.walk(root, followlinks=False, onerror=errors.append):
        dirs[:] = [
            n
            for n in dirs
            if not (Path(parent) / n).is_symlink()
            and not getattr(Path(parent) / n, "is_junction", lambda: False)()
        ]
        for n in files:
            if n.casefold() == "ze1_data.bin":
                found.append(Path(parent) / n)
    if errors:
        raise ValueError(
            "Access denied, select a narrower directory / 部分目录不可访问，请直接选择游戏目录。"
            + str(errors[0])
        )
    return sorted(found)


def select_pc(path):
    matches = find_pc(path)
    if not matches:
        raise ValueError(
            "Missing ze1_data.bin / 未发现 ze1_data.bin。请确认选中了《999》的 PC 资源目录。"
        )
    if len(matches) > 1:
        raise ValueError(
            "Multiple archives, choose one / 找到多个副本，请直接指定其中一个文件：\n"
            + "\n".join(map(str, matches))
        )
    return matches[0]


def checkpc(path):
    if path.stat().st_size != PC_SIZE or digest(path) != PC_SHA:
        raise ValueError(
            "Unsupported archive / ze1_data.bin 版本不同或不完整。当前仅接受说明中已验证的原版资源。"
        )


def resolve(index, lang):
    return [
        (
            row,
            [
                bank.resolve_archive_message(index, m, lang)
                for m in bank.alignment_message_ids(row)
            ],
        )
        for row in meta("plan")
    ]


def texture(f, index, key, expected):
    off, by_key = index
    item = by_key[key]
    f.seek(off + item[0])
    raw = crypt(f.read(item[2]), key)
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("PC 头像资源版本不匹配。请关闭头像选项。")
    return raw


def ds_head(rom, name, cx, cy, size):
    # Assemble the base sprite and its eye/mouth layers from the supplied ROM.
    data = rom.getFileByName("cha/" + name + "_tuujyou.dat")

    def u(p):
        return struct.unpack_from("<I", data, p)[0]

    p = u(u(4) + 64)
    palette, base, t, eyes, mouth = struct.unpack_from("<5I", data, p + 20)
    image = np.zeros((256, 256), dtype=np.uint8)

    def tile(x, y, w, h, pos):
        if x + w > 256 or y + h > 256:
            raise ValueError("Unsupported sprite layout: " + name)
        image[y : y + h, x : x + w] = np.frombuffer(data, np.uint8, w * h, pos).reshape(
            h, w
        )

    while True:
        w, h, x, y, offset = struct.unpack_from("<5H", data, t)
        if not w:
            break
        tile(x, y, w, h, base + offset)
        t += 10
    for layer in (eyes, mouth):
        if layer:
            tile(*struct.unpack_from("<HHBB", data, layer), u(layer + 16))
    colors = np.frombuffer(data, "<u2", 256, palette)[image]
    rgb = np.stack(
        [((colors >> shift) & 31) * 8 for shift in (0, 5, 10)], axis=-1
    ).astype("uint8")
    rgb[colors == colors[0, 0]] = [13, 41, 61]
    x, y = cx - size // 2, max(0, cy - size // 2)
    return Image.fromarray(rgb[y : y + size, x : x + size])


def heads(pc, index, rom, mixed):
    sprites = [
        ("ichimiya", 92, 37, 70),
        ("nirusu1", 94, 44, 70),
        ("santa", 87, 59, 77),
        ("yotuba", 89, 82, 72),
        None,
        ("akane", 93, 72, 61),
        ("seven", 86, 32, 69),
        ("yashiro", 89, 64, 74),
        ("kubota", 96, 54, 70),
    ]
    for j, (key, digest) in enumerate(
        zip(meta("portrait-keys"), meta("portraits"), strict=True)
    ):
        if mixed and sprites[j]:
            yield ds_head(rom, *sprites[j])
        else:
            yield texture(pc, index, key, digest)


def _limit_voice(x):
    high = np.abs(x) > 24576
    x[high] = np.sign(x[high]) * (
        24576 + 6400 * np.tanh((np.abs(x[high]) - 24576) / 6400)
    )
    return x


def boost_voice(pcm):
    """Target 4/3 of the previous RMS with a single gain per line."""
    samples = np.asarray(pcm, dtype=np.float64)
    gain = 2.0
    if np.any(np.abs(samples) > 12288):
        # Compensate for the limiter without changing gain mid-sentence.
        # Bound extra gain for heavily compressed or already loud lines.
        target = np.sum(_limit_voice(samples * 1.5) ** 2) * (16 / 9)
        for _ in range(3):
            energy = np.sum(_limit_voice(samples * gain) ** 2)
            if energy >= target * 0.998:
                break
            gain = min(2.7, gain * (target / energy) ** 0.5)
    return np.rint(_limit_voice(samples * gain)).astype(np.int16)


def encode_chunk(args):
    path, lang, template, first, records = args
    silence = np.zeros(round(bank.SAMPLE_RATE * 0.065), dtype=np.int16)
    results = []
    with path.open("rb") as pc:
        for i, (row, parts) in enumerate(records, first):
            pcm, _ = bank.compose_voice_pcm(pc, row, lang, parts, silence)
            results.append(
                bank.build_se(template, boost_voice(pcm), bank.SAMPLE_RATE, IDS[i], f"SE_V{i:04d}")
            )
    return results


def pcm_bank(path, index, lang, template, log):
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing

    records = resolve(index, lang)
    count = min(5, max(1, (os.cpu_count() or 2) - 1))
    tasks = [
        (path, lang, template, i, records[i : i + 50])
        for i in range(0, len(records), 50)
    ]
    with ProcessPoolExecutor(
        count, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        done = 0
        for block in pool.map(encode_chunk, tasks):
            done += len(block)
            log(f"{lang.upper()} voices / 语音 {done} / {len(records)}")
            yield from block


def boost_pack(stream):
    """Apply the same gain to legacy pre-encoded packs without changing timing."""
    import voice_audio as va

    for i, data in enumerate(stream):
        info = va.validate_se(data, f"SE_V{i:04d}", IDS[i])
        start = info.pcmd_offset + va.CHUNK_HEADER_SIZE
        end = start + info.pcmd_size
        samples = va.decode_nds_ima(data[start:end])
        encoded = va.encode_ima_adpcm(boost_voice(samples))
        if len(encoded) != info.pcmd_size:
            raise ValueError("Voice sample length changed")
        yield data[:start] + encoded + data[end:]


def packs(p, lang):
    if p.is_dir():
        provenance = p / ".voice-bank-build.json"
        if (
            provenance.is_file()
            and json.loads(provenance.read_text(encoding="utf8"))["language"] != lang
        ):
            raise ValueError("语音目录的语言与选择不一致")
        for i in range(len(IDS)):
            yield (p / f"se_v{i:04d}.se").read_bytes()
        return
    with p.open("rb") as f:
        magic, v, n, l, flags, begin, offset, total, idxhash, bodyhash = struct.unpack(
            "<8sII4sIQQQ32s32s", f.read(112)
        )
        if (
            magic != b"NVPACK01"
            or v not in (1, 2)
            or n != len(IDS)
            or l.rstrip(b"\0") != lang.encode()
            or flags
            or begin != 80 + 32 * v
            or offset != (begin + n * 40 + 15) & ~15
            or offset + total != p.stat().st_size
        ):
            raise ValueError(
                "Invalid voice pack or language / 语音包格式、数量或语言不匹配"
            )
        extra = b"NVPACK02-INDEX\0" + f.read(32) if v == 2 else b""
        tab = f.read(n * 40)
        if hashlib.sha256(extra + tab).digest() != idxhash:
            raise ValueError("语音包索引校验失败")
        f.seek(offset)
        sha = hashlib.sha256()
        for size, a, b, expected in struct.iter_unpack("<IHH32s", tab):
            if a or b or not 0 < size < 4 * 1024 * 1024:
                raise ValueError("语音包条目异常")
            data = f.read(size)
            sha.update(data)
            if hashlib.sha256(data).digest() != expected:
                raise ValueError("语音条目校验失败")
            yield data
        if f.tell() != offset + total or sha.digest() != bodyhash:
            raise ValueError("语音包校验失败")


def runtime(portraits, locale, font=None, us=False, alltest=False):
    # The compiled ARM9 module contains only code and menu definitions.
    name = ("usa" if us else "menu") + ("-alltest" if alltest else "") + ".arm"
    b = bytearray((ROOT / name).read_bytes())
    assert len(b) < 0x3900 - 68
    end = len(b)
    b.extend(bytes(0x7D00 - end))
    font = ImageFont.truetype(
        str(
            font
            or Path(os.environ.get("WINDIR", "C:/Windows"))
            / "Fonts"
            / ("simsun.ttc" if locale == "zh" else "consola.ttf")
        ),
        12 if locale == "zh" else 11,
    )
    labels = meta("ui")[locale]
    if alltest:
        labels[74] = "Dev only" if locale == "en" else "仅供开发"
    chars = list(dict.fromkeys("".join(labels)))
    for i, line in enumerate(labels):
        assert len(line) < 32
        offset = 0x3900 + 32 * i
        b[offset : offset + len(line)] = bytes(chars.index(c) + 1 for c in line)
    for i, c in enumerate(chars):
        b[0x7C00 + i] = int(ord(c) < 128)
    assert len(chars) * 28 <= 0x1800
    for i, c in enumerate(chars):
        im = Image.new("1", (12, 14))
        draw = ImageDraw.Draw(im)
        if locale == "en":
            draw.text((0, 0), c, font=font, fill=1)
        else:
            draw.text((0, 0), c, font=font, fill=1)
        for y in range(14):
            struct.pack_into(
                "<H",
                b,
                0x5000 + i * 28 + y * 2,
                sum(im.getpixel((x, y)) << x for x in range(12)),
            )
    for j, (x, y, w) in enumerate(
        [
            (106, 65, 126),
            (103, 64, 125),
            (115, 66, 125),
            (107, 70, 123),
            (89, 66, 130),
            (102, 70, 120),
            (106, 62, 124),
            (94, 64, 122),
            (108, 63, 122),
        ]
    ):
        if portraits and isinstance(portraits[j], Image.Image):
            im = portraits[j].resize((32, 32), Image.Resampling.LANCZOS)
        elif portraits:
            im = Image.open(io.BytesIO(portraits[j])).convert("RGB")
            im = im.crop(
                (x - w // 2, y - w // 2, x - w // 2 + w, y - w // 2 + w)
            ).resize((32, 32), Image.Resampling.LANCZOS)
        else:
            im = Image.new("RGB", (32, 32), (8, 28, 50))
            draw = ImageDraw.Draw(im)
            seg = [
                (9, 4, 22, 6),
                (20, 4, 22, 16),
                (20, 15, 22, 27),
                (9, 25, 22, 27),
                (9, 15, 11, 27),
                (9, 4, 11, 16),
                (9, 14, 22, 16),
            ]
            for k in (
                "12",
                "01643",
                "01623",
                "5612",
                "05623",
                "056234",
                "012",
                "0123456",
                "012356",
            )[j]:
                draw.rectangle(seg[int(k)], fill=(104, 227, 224))
        im = im.quantize(15)
        rgb = np.array(im.getpalette()[:45]).reshape(-1, 3) // 8
        for i, v in enumerate(rgb @ [1, 32, 1024]):
            struct.pack_into("<H", b, 0x6800 + j * 32 + 2 * i + 2, int(v))
        px = np.asarray(im).flatten() + 1
        b[0x6920 + j * 512 : 0x6920 + (j + 1) * 512] = (
            px[::2] + 16 * px[1::2]
        ).tobytes()
    return b, end
