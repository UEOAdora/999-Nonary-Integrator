"""999 BSKJ ACG in-game saves. Convert a copy, never edit the original."""
import json
from pathlib import Path
import struct
import sys
import os
from datetime import datetime
import zlib

PAGES = json.loads(Path(__file__).with_name("save_pages.json").read_text("ascii"))
MODES = {"voice": 1, "chart": 2, "original": 0}
LABEL = ["ACG 原版", "仅语音版", "流程图版"]
STRIDE, SIZE, RAW = 0x4000, 0x3600, 65536
REVERSE = bytes(int(f"{v:08b}"[::-1], 2) for v in range(256))


def checksum(block):
    # Non-reflected CRC-32 of the SKP_0049 payload, init 0, xorout ~0.
    v = zlib.crc32(block[16:SIZE].translate(REVERSE), 0xffffffff)
    return int(f"{v:032b}"[::-1], 2)


def u16(block, pos):
    return struct.unpack_from("<H", block, pos)[0]


def relocate(block, target):
    script = str(u16(block, 0xf5e))
    if script not in PAGES:
        raise ValueError("未识别的脚本编号。")
    name, pages = PAGES[script]
    if name.lower() == "start":
        return "起始记录"
    title = b''.join(block[p:p+80].split(b'\0')[0] for p in (16,96))
    if title.isascii() and title != b'NONE':
        raise ValueError("无法确认日版 ACG 存档。")
    if not pages:
        if name not in 'A01 A11 A12 A21 A31 A32 A41 A42 B11 B12 B21 B31 B32 C21 C31 C32'.split():
            raise ValueError(f"{name} 不是支持的剧情存档。")
        return f"{name} 密室脚本相同"
    # Match both the script and the original game page marker. Columns:
    # unpatched ACG, voice only, flowchart. Ignore synthetic jump markers.
    page = u16(block, 0x2d7e)
    x, y = u16(block, 0x1062), u16(block, 0x106e)
    pos = pages.get(str(page))
    if not pos or x not in pos:
        raise ValueError(f"{name} 第 {page} 页无法匹配。请回原版本换一段普通对白存档。")
    if pos[target] == x:
        return f"{name} 第 {page} 页位置通用或已匹配"
    if u16(block, 0x1730) != int(script):
        raise ValueError(f"{name} 脚本上下文不一致，请在普通对白处另存。")
    # A distant second pointer might cross another insertion.
    if abs(x-y) > 8:
        for col, addr in enumerate(pos):
            if addr == x and len({t[target]-t[col] for t in pages.values()}) != 1:
                raise ValueError(f"{name} 第 {page} 页含跨段返回位置，暂不支持。")
    new_y = y + pos[target] - x
    if not 0 <= new_y <= 65535:
        raise ValueError("无法可靠转换返回位置。")
    struct.pack_into("<H", block, 0x1062, pos[target])
    struct.pack_into("<H", block, 0x106e, new_y)
    struct.pack_into("<I", block, 8, checksum(block))
    return f"{name} 第 {page} 页，位置 {x} → {pos[target]}"


def convert(data, mode):
    target = MODES[mode]
    if len(data) < RAW:
        raise ValueError("文件不足 64 KiB，请选择正常游戏存档。")
    tail = data[RAW:]
    if tail:
        footer = (len(tail) == 122 and tail.startswith(b'|<--Snip above here')
                  and tail.endswith(b'|-DESMUME SAVE-|'))
        padded = len(data) in (131072, 262144, 524288, 1048576) and (
            tail == bytes(len(tail)) or tail == b'\xff' * len(tail))
        if not (footer or padded):
            raise ValueError("无法识别文件尾部。请使用标准 SAV 或 DSV。")
    out = bytearray(data)
    notes = []
    for off in (0, 2*STRIDE):
        b = out[off:off+SIZE]
        if b != out[off+STRIDE:off+STRIDE+SIZE]:
            raise ValueError("存档镜像副本不一致，可能写入未完成。请使用完整备份。")
        if b == bytes(SIZE) or b == b'\xff'*SIZE:
            continue
        if b[:8] != b'SKP_0049' or checksum(b) != int.from_bytes(b[8:12], 'little'):
            raise ValueError("文件头或 CRC 校验错误。请使用未损坏的存档。")
        notes.append((int.from_bytes(b[12:16], 'little'), relocate(b, target)))
        for i in (off, off+STRIDE):
            out[i:i+SIZE] = b
    if not notes or max(notes)[1] == "起始记录":
        raise ValueError("没有可继续的剧情记录，请在对白处存档。")
    return bytes(out), max(notes)[1]


def save_new(path, data):
    # Exclusive creation protects against collisions even between simultaneous runs.
    with path.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    if path.read_bytes() != data:
        raise OSError(f"文件回读不一致，请勿使用此文件：{path}")


def write_copy(src, mode, dst=None):
    src = Path(src).absolute()
    if src.suffix.lower() not in ('.sav', '.dsv') or src.stat().st_size > 1048576:
        raise ValueError("请选择 .sav 或 .dsv 游戏存档，最大 1 MiB。")
    data = src.read_bytes()
    if (src.suffix.lower() == '.dsv') != (len(data) == RAW + 122):
        raise ValueError("存档格式与扩展名不一致。请勿直接修改 SAV / DSV 扩展名。")
    result, note = convert(data, mode)
    if convert(result, mode)[0] != result:
        raise ValueError("输出复检失败，未写入。")
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    dst = Path(dst).absolute() if dst else src.with_name(src.stem + '_' + mode + src.suffix)
    if dst.suffix.lower() != src.suffix.lower():
        raise ValueError("输出扩展名应与原档一致。")
    if dst.exists():
        raise FileExistsError(f"已有文件，禁止覆盖。请换一个新文件名。\n{dst}")
    folder = src.parent / "999_Save_Backups"
    backup = folder / f"{src.stem}_{stamp}_before_{mode}{src.suffix}"
    try:
        folder.mkdir(exist_ok=True)
        save_new(backup, data)
    except OSError as e:
        raise OSError(f"备份失败，未生成转换档。请检查目录权限与剩余空间。\n{e}") from e
    try:
        if src.read_bytes() != data:
            raise ValueError("原档在转换期间发生变化。请关闭游戏后重试。")
        save_new(dst, result)
    except (ValueError, OSError) as e:
        raise OSError(f"未能完成转换。原档备份保留在：\n{backup}\n{e}") from e
    return dst, backup, note, result != data


def gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    root = tk.Tk()
    root.title("999 存档转换器  ·  ACG 汉化版")
    root.configure(bg="#eef3f8")
    root.resizable(False, False)
    root.option_add("*Font", ("Microsoft YaHei UI", 10))
    panel = tk.Frame(root, bg="white", padx=24, pady=18)
    panel.pack(padx=14, pady=14)
    src, mode, dest = tk.StringVar(), tk.StringVar(value="chart"), tk.StringVar()
    last = [None]

    def label(text, bold=False, color="#182f48"):
        tk.Label(panel, text=text, bg="white", fg=color,
                 font=("Microsoft YaHei UI", 11 if bold else 10, "bold" if bold else "normal"),
                 justify="left").pack(anchor="w", pady=(10 if bold else 2, 2))

    def suggest():
        if src.get():
            p = Path(src.get())
            f = p.with_name(p.stem + "_" + mode.get() + p.suffix)
            if f.exists():
                f = f.with_stem(f.stem + datetime.now().strftime("_%Y%m%d_%H%M%S_%f"))
            dest.set(str(f))

    def choose():
        f = filedialog.askopenfilename(title="选择原始游戏存档",
                                      filetypes=[("游戏存档", "*.sav *.dsv")])
        if f:
            src.set(f)
            suggest()
            last[0] = None
            backup_btn.configure(state="disabled")
            status.set("请选择接下来要运行的版本。")

    def choose_out():
        if not src.get():
            return choose()
        p = Path(dest.get())
        f = filedialog.asksaveasfilename(initialdir=str(p.parent), initialfile=p.name,
                                         defaultextension=p.suffix, confirmoverwrite=False,
                                         filetypes=[("新存档", "*" + p.suffix)])
        if f:
            dest.set(f)

    def field(var, command):
        bar = tk.Frame(panel, bg="white")
        bar.pack(fill="x", pady=3)
        entry = ttk.Entry(bar, textvariable=var, width=54, state="readonly")
        entry.pack(side="left", padx=(0, 8))
        var.trace_add("write", lambda *_: root.after_idle(lambda: entry.xview_moveto(1)))
        ttk.Button(bar, text="浏览…", command=command).pack(side="right")

    def apply():
        if not src.get():
            choose()
            return
        try:
            out, bak, note, changed = write_copy(src.get(), mode.get(), dest.get())
        except (ValueError, OSError) as err:
            status.set("转换未完成，原文件未改动。")
            messagebox.showerror("转换未完成", str(err))
            return
        last[0] = bak.parent
        backup_btn.configure(state="normal")
        status.set(note + "  ·  备份与输出已校验")
        msg = "转换成功" if changed else "已匹配目标位置，已另存副本"
        messagebox.showinfo(msg, f"{LABEL[MODES[mode.get()]]}　{note}\n\n转换档\n{out}\n\n原档备份\n{bak}\n\n请用副本测试，确认剧情位置后再保存。")
        suggest()

    tk.Label(panel, text="999   存档转换器", bg="white", fg="#163552",
             font=("Microsoft YaHei UI", 18, "bold")).pack(anchor="w")
    label("适用日版 ACG 汉化底本  ·  游戏内 SAV / DSV  ·  请先关闭游戏")
    label("1   原始存档", True)
    field(src, choose)
    label("2   转换后要玩的版本", True)
    row = tk.Frame(panel, bg="white")
    row.pack(anchor="w")
    for k, i in MODES.items():
        tk.Radiobutton(row, text=LABEL[i], variable=mode, value=k,
                       bg="white", command=suggest).pack(side="left", padx=(0, 30))
    label("3   新存档位置", True)
    field(dest, choose_out)
    label("自动备份至原档旁的 999_Save_Backups，按时间保留每次备份。", True, "#126255")
    label("ACG 原版指未打语音补丁的汉化版。转换保留已有音量记录。")
    status = tk.StringVar(value="原档和已有备份都会保留。")
    tk.Label(panel, textvariable=status, bg="white", fg="#405877").pack(anchor="w", pady=8)
    bottom = tk.Frame(panel, bg="white")
    bottom.pack(fill="x")
    backup_btn = ttk.Button(bottom, text="打开备份目录", state="disabled",
                            command=lambda: os.startfile(last[0]))
    backup_btn.pack(side="left")
    tk.Button(bottom, text="备份并转换", bg="#126255", fg="white", relief="flat",
              padx=24, pady=6, command=apply).pack(side="right")
    root.mainloop()


def main():
    if len(sys.argv) == 1:
        gui()
        return
    import argparse
    parser = argparse.ArgumentParser(description="999 ACG save converter")
    parser.add_argument("source", type=Path)
    parser.add_argument("--to", required=True, choices=MODES)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        result = write_copy(args.source, args.to, args.out)
    except (OSError, ValueError) as e:
        if sys.stderr:
            print(e, file=sys.stderr)
        return 1
    if sys.stdout:
        print(*result[:3], sep="\n")


if __name__ == "__main__":
    sys.exit(main())
