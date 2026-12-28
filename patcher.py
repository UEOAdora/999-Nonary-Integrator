"""Local 999 patcher. Double-click or invoke from the command line."""

import multiprocessing

if __name__ == "__main__":
    multiprocessing.freeze_support()
import argparse, sys, queue, threading, os
from pathlib import Path
import engine, resources as res

DEV_WARNING = "AllTest - Development only. All nodes and spoilers visible. Collectibles, files and route flags may be wrong. Use a separate save.\nAllTest 仅建议开发使用。全节点开放，含剧透。收集品、文件和剧情标记可能缺失或异常，请使用独立存档。"


def gui():
    import tkinter as tk
    from tkinter import ttk, filedialog as dialog, messagebox

    root = tk.Tk()
    root.title("999  |  Nonary Integrator  0.29 beta")
    root.minsize(860, 495)
    pane = ttk.Frame(root, padding=20)
    pane.pack(fill="both", expand=True)
    pane.columnconfigure(1, weight=1)
    ttk.Label(
        pane, text="999    /    Nonary Integrator", font=("Segoe UI", 17, "bold")
    ).grid(row=0, column=0, columnspan=3, sticky="w")
    ttk.Label(
        pane,
        text="Offline  •  Supply your own game files     本地构建 · 请自备游戏文件",
    ).grid(row=1, column=0, columnspan=3, sticky="w", pady=(2, 12))
    fields = {}

    def select(k):
        if k == "out":
            p = dialog.asksaveasfilename(
                defaultextension=".nds",
                filetypes=[("Nintendo DS", "*.nds")],
                initialfile="999-custom.nds",
            )
        elif k == "pc":
            p = dialog.askdirectory()
        else:
            p = dialog.askopenfilename(filetypes=[("Nintendo DS", "*.nds")])
        if not p:
            return
        fields[k].set(p)
        if k == "rom":
            with open(p, "rb") as f:
                code = f.read(16)[12:16]
            msg.set(
                {b"BSKE": "BSKE  /  USA", b"BSKJ": "BSKJ  /  Japan"}.get(
                    code, "Unknown / 未识别的版本"
                )
            )
            fields["out"].set(str(Path(p).with_name(Path(p).stem + "-custom.nds")))

    for row, (key, title) in enumerate(
        [
            ("rom", "NDS game / 原始镜像"),
            ("pc", "PC folder / 游戏目录"),
            ("out", "Output / 新镜像"),
        ],
        2,
    ):
        fields[key] = tk.StringVar()
        ttk.Label(pane, text=title).grid(row=row, column=0, sticky="w", pady=6)
        ttk.Entry(pane, textvariable=fields[key], width=54).grid(
            row=row, column=1, sticky="ew", padx=10
        )
        ttk.Button(pane, text="Browse / 选择", command=lambda k=key: select(k)).grid(
            row=row, column=2
        )
    ttk.Label(
        pane,
        text="Audio from PC folder / 自动从 PC 目录的 ze1_data.bin 读取所选语言配音",
    ).grid(row=5, column=0, columnspan=3, sticky="w", pady=6)
    opts = ttk.Frame(pane)
    opts.grid(row=7, column=0, columnspan=3, sticky="w", pady=6)

    def choices(title, values, index):
        ttk.Label(opts, text=title).pack(side="left")
        t = ttk.Combobox(opts, values=values, state="readonly", width=19)
        t.current(index)
        t.pack(side="left", padx=10)
        return t

    voice = choices("Audio / 配音", ["Japanese / 日语", "English / 英语"], 0)
    chart = choices(
        "Mode / 模式",
        ["Voice only / 仅语音", "+ Flow EN / 英文测试版", "+ Flow ZH / 中文测试版"],
        0,
    )
    chart.configure(width=26)
    ttk.Label(pane, text="Portraits / 头像").grid(row=8, column=0, sticky="w")
    facebtn = ttk.Combobox(
        pane,
        state="disabled",
        width=32,
        values=[
            "NDS 8 + PC Junpei / 仅淳平用 PC",
            "All PC / 全部使用 PC",
            "Numbers / 仅数字",
        ],
    )
    facebtn.current(0)
    facebtn.grid(row=8, column=1, sticky="w", padx=10, pady=5)
    audio_panel = ttk.Frame(pane)
    audio_panel.grid(row=6, column=0, columnspan=2, sticky="w", pady=6)

    def level(label, default, maximum=100):
        ttk.Label(audio_panel, text=label).pack(side="left")
        t = ttk.Combobox(
            audio_panel, state="readonly", values=list(range(0, maximum + 1, 10)), width=4
        )
        t.set(str(default))
        t.pack(side="left", padx=(5, 14))
        return t

    voice_level = level("Voice / 人声", engine.VOICE_DEFAULT, engine.VOICE_MAX)
    music_level = level("Music / 配乐", 100)
    sfx_level = level("SFX / 音效", 100)
    dev = tk.BooleanVar(value=False)
    devbtn = ttk.Checkbutton(
        pane,
        text="AllTest - Development only / 全开仅建议开发使用，收集品可能异常",
        variable=dev,
        state="disabled",
    )
    devbtn.grid(row=9, column=0, columnspan=3, sticky="w", pady=4)

    def toggle(event):
        dev.set(False)
        state = "disabled" if chart.current() == 0 else "normal"
        devbtn.configure(state=state)
        facebtn.configure(state="disabled" if chart.current() == 0 else "readonly")

    chart.bind(
        "<<ComboboxSelected>>",
        toggle,
    )
    notice = (res.ROOT / "NOTICE.txt").read_text(encoding="utf8")

    def show_notice():
        top = tk.Toplevel(root)
        top.title("Copyright & risks / 版权与风险")
        text = tk.Text(top, wrap="word", width=82, height=26, padx=14, pady=14)
        scroll = ttk.Scrollbar(top, command=text.yview)
        text.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        text.pack(fill="both", expand=True)
        text.insert("1.0", notice)
        text.configure(state="disabled")

    ttk.Button(
        pane, text="Copyright & risks / 版权与免责声明", command=show_notice
    ).grid(row=6, column=0, columnspan=3, sticky="e")
    ttk.Label(
        pane,
        text="Unofficial • Use authorized copies only • Back up saves • Optional flowchart is experimental\n非官方工具 · 仅使用有权修改的副本 · 请备份存档 · 流程图测试版可能导致卡死或进度丢失",
    ).grid(row=12, column=0, columnspan=3, sticky="w")
    messages = queue.Queue()
    msg = tk.StringVar(value="Ready / 就绪")

    def progress(t):
        messages.put(("log", t))

    def work(opts):
        try:
            if opts["pc"]:
                progress("Scanning folders / 正在查找 ze1_data.bin")
                opts["pc"] = res.select_pc(opts["pc"])
            engine.run(**opts, log=progress)
            messages.put(("done", opts["out"]))
        except Exception as ex:
            messages.put(("error", str(ex) or type(ex).__name__))

    def start():
        opt = {k: v.get().strip().strip('"') or None for k, v in fields.items()}
        if not opt["rom"] or not opt["out"]:
            messagebox.showerror("999", "Select NDS and output / 请选择镜像与输出路径")
            return
        if not opt["pc"]:
            messagebox.showerror("999", "Select PC folder / 请选择 PC 游戏目录")
            return
        opt.update(
            voice_level=int(voice_level.get()),
            music_level=int(music_level.get()),
            sfx_level=int(sfx_level.get()),
            lang=("jp", "en")[voice.current()],
            chart=("off", "en", "zh")[chart.current()],
            alltest=dev.get() and chart.current() != 0,
            faces=facebtn.current() == 1 and chart.current() != 0,
            mixed=facebtn.current() == 0 and chart.current() != 0,
        )
        if opt["alltest"]:
            if not messagebox.askokcancel(
                "AllTest", DEV_WARNING, default="cancel", icon="warning"
            ):
                return
        elif opt["chart"] != "off" and not messagebox.askokcancel(
            "Experimental / 测试版",
            "Flowchart writes progress to saves. Back up before playing. Continue?\n流程图会向存档写入进度，可能出现跳转异常或丢档。请先备份。继续构建吗？",
        ):
            return
        btn.configure(state="disabled")
        bar.start()
        threading.Thread(target=work, args=(opt,), daemon=True).start()

    bar = ttk.Progressbar(pane, mode="indeterminate")
    bar.grid(row=10, column=0, columnspan=3, sticky="ew", pady=(10, 4))
    ttk.Label(pane, textvariable=msg, wraplength=530).grid(
        row=11, column=0, columnspan=2, sticky="w"
    )
    btn = ttk.Button(pane, text="Build / 开始构建", command=start)
    btn.grid(row=11, column=2, pady=12)

    def poll():
        while not messages.empty():
            kind, t = messages.get()
            msg.set(t)
            if kind != "log":
                bar.stop()
                btn.configure(state="normal")
                if kind == "error":
                    messagebox.showerror("Build failed / 构建失败", t)
                else:
                    messagebox.showinfo("Complete / 完成", t)
        root.after(150, poll)

    root.protocol(
        "WM_DELETE_WINDOW",
        lambda: (
            root.destroy()
            if "disabled" not in btn.state()
            else messagebox.showinfo("999", "Build running / 请等待当前任务完成")
        ),
    )
    poll()
    root.mainloop()


def main():
    if len(sys.argv) == 1:
        return gui()
    p = argparse.ArgumentParser(description="999 / Build a local NDS copy")
    for key in ("rom", "out", "pc", "voice", "font"):
        p.add_argument("--" + key, type=Path, required=key in ["rom", "out"])
    p.add_argument("--lang", choices=["jp", "en"], default="jp")
    p.add_argument(
        "--chart",
        choices=["en", "zh", "off"],
        default="off",
        help="Optional experimental flowchart / 测试版流程图，默认关闭",
    )
    portraits = p.add_mutually_exclusive_group()
    portraits.add_argument("--faces", action="store_true", help="All PC portraits")
    portraits.add_argument(
        "--mixed", action="store_true", help="NDS portraits plus PC Junpei"
    )
    p.add_argument("--alltest", action="store_true", help=DEV_WARNING)
    for name, default in (("voice", engine.VOICE_DEFAULT), ("music", 100), ("sfx", 100)):
        p.add_argument(
            "--" + name + "-level",
            type=int,
            choices=range(0, engine.VOICE_MAX + 1 if name == "voice" else 101, 10),
            default=default,
            help=f"Initial {name} mix (default {default})",
        )
    args = p.parse_args()
    if args.alltest and args.chart == "off":
        p.error("--alltest requires --chart en or --chart zh")
    print(
        "Unofficial. Authorized copies only. Back up saves. See NOTICE.txt / 非官方工具，请备份存档并阅读版权声明。"
    )
    if args.chart != "off":
        print("Experimental flowchart modifies save data / 测试版流程图会写入存档")
    engine.run(**vars(args))


if __name__ == "__main__":
    main()
