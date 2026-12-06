import os, json, shutil, subprocess, threading, uuid, tkinter as tk
from pathlib import Path
from tkinter import ttk, filedialog, messagebox, simpledialog

try:
    import minecraft_launcher_lib as mcl
except ImportError:
    mcl = None

APP_NAME = "NOVA REWEEZ"
ROOT = Path(os.getenv("APPDATA", str(Path.home()))) / ".nova-reweez"
GAME = ROOT / "instances" / "default"
CFG = ROOT / "launcher.json"

class NovaLauncher(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("980x680")
        self.minsize(820, 580)
        self.configure(bg="#101116")
        ROOT.mkdir(parents=True, exist_ok=True)
        GAME.mkdir(parents=True, exist_ok=True)
        self.cfg = self.read_cfg()
        self.versions = []
        self.make_ui()
        self.refresh_versions()
        self.refresh_files()

    def read_cfg(self):
        try: return json.loads(CFG.read_text("utf-8"))
        except: return {"ram": 4, "java": "java", "nickname": "", "profile": "FPS"}

    def save_cfg(self):
        CFG.write_text(json.dumps(self.cfg, ensure_ascii=False, indent=2), "utf-8")

    def page(self, name):
        f = tk.Frame(self.tabs, bg="#181a22")
        self.tabs.add(f, text=name)
        return f

    def heading(self, p, title, subtitle=""):
        tk.Label(p, text=title, bg="#181a22", fg="#ff465e",
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", padx=22, pady=(20, 3))
        if subtitle:
            tk.Label(p, text=subtitle, bg="#181a22", fg="#aeb2c0",
                     font=("Segoe UI", 9)).pack(anchor="w", padx=22, pady=(0, 12))

    def make_ui(self):
        top = tk.Frame(self, bg="#171922", height=82); top.pack(fill="x")
        tk.Label(top, text="✦ NOVA REWEEZ", bg="#171922", fg="#ff465e",
                 font=("Segoe UI", 23, "bold")).pack(side="left", padx=24, pady=18)
        tk.Label(top, text="MINECRAFT JAVA LAUNCHER", bg="#171922", fg="#aeb2c0",
                 font=("Segoe UI", 9, "bold")).pack(side="right", padx=24)
        style = ttk.Style(); style.theme_use("clam")
        style.configure("TNotebook", background="#101116", borderwidth=0)
        style.configure("TNotebook.Tab", background="#292c38", foreground="white", padding=(16, 10))
        style.map("TNotebook.Tab", background=[("selected", "#b51f3b")])
        style.configure("TButton", background="#b51f3b", foreground="white", padding=8)
        style.configure("TLabel", background="#181a22", foreground="white")
        style.configure("TCombobox", fieldbackground="#292c38", foreground="white")
        self.tabs = ttk.Notebook(self); self.tabs.pack(fill="both", expand=True, padx=16, pady=14)
        self.t_play = self.page("Играть")
        self.t_versions = self.page("Версии и Fabric")
        self.t_mods = self.page("Моды")
        self.t_packs = self.page("Ресурспаки")
        self.t_opt = self.page("Оптимизация")
        self.t_settings = self.page("Настройки")
        self.make_play(); self.make_versions()
        self.make_file_page(self.t_mods, "mods", "Моды")
        self.make_file_page(self.t_packs, "resourcepacks", "Ресурспаки")
        self.make_optimization(); self.make_settings()
        bottom = tk.Frame(self, bg="#101116"); bottom.pack(fill="x", padx=16, pady=(0, 12))
        self.status = tk.StringVar(value="Готово")
        tk.Label(bottom, textvariable=self.status, bg="#101116", fg="#aeb2c0").pack(side="left")
        ttk.Button(bottom, text="ЗАПУСТИТЬ MINECRAFT", command=self.launch).pack(side="right")

    def make_play(self):
        p = self.t_play
        self.heading(p, "Добро пожаловать в Nova Reweez",
                     "Самостоятельный интерфейс установки и запуска Minecraft Java.")
        self.nick = tk.StringVar(value=self.cfg.get("nickname", "Player"))
        self.play_version = tk.StringVar(value=self.cfg.get("version", ""))
        row = tk.Frame(p, bg="#181a22"); row.pack(anchor="w", padx=22, pady=10)
        tk.Label(row, text="Игровой ник", bg="#181a22", fg="white").pack(side="left")
        ttk.Entry(row, textvariable=self.nick, width=24).pack(side="left", padx=10)
        tk.Label(p, text="Выбранная версия:", bg="#181a22", fg="#aeb2c0").pack(anchor="w", padx=22, pady=(20, 2))
        self.play_version_box = ttk.Combobox(p, textvariable=self.play_version, width=36)
        self.play_version_box.pack(anchor="w", padx=22)
        tk.Label(p, text=f"Папка игрового профиля: {GAME}", bg="#181a22", fg="#777d8e",
                 wraplength=850).pack(anchor="w", padx=22, pady=22)
        tk.Label(p, text="Выбери версию, установи Minecraft/Fabric во вкладке «Версии и Fabric», затем нажми запуск.",
                 bg="#181a22", fg="#d0d2da", wraplength=850).pack(anchor="w", padx=22, pady=4)

    def ready(self):
        if mcl is None:
            messagebox.showerror(APP_NAME, "Библиотека не установлена. Запусти pip install -r requirements.txt")
            return False
        return True

    def make_versions(self):
        p = self.t_versions
        self.heading(p, "Каталог Minecraft", "Список релизов и снапшотов загружается из официальных метаданных Mojang.")
        row = tk.Frame(p, bg="#181a22"); row.pack(anchor="w", padx=22, pady=8)
        self.version = tk.StringVar(value="1.21.4")
        self.version_box = ttk.Combobox(row, textvariable=self.version, width=30)
        self.version_box.pack(side="left")
        ttk.Button(row, text="Обновить список", command=self.refresh_versions).pack(side="left", padx=8)
        ttk.Button(row, text="Установить Minecraft", command=self.install_minecraft).pack(side="left")
        row2 = tk.Frame(p, bg="#181a22"); row2.pack(anchor="w", padx=22, pady=18)
        tk.Label(row2, text="Fabric Loader", bg="#181a22", fg="white").pack(side="left")
        self.fabric = tk.StringVar()
        self.fabric_box = ttk.Combobox(row2, textvariable=self.fabric, width=24)
        self.fabric_box.pack(side="left", padx=10)
        ttk.Button(row2, text="Получить версии Fabric", command=self.refresh_fabric).pack(side="left")
        ttk.Button(row2, text="Установить Fabric", command=self.install_fabric).pack(side="left", padx=8)
        tk.Label(p, text="Установка выполняется в отдельную папку Nova Reweez, официальный лаунчер не открывается.",
                 bg="#181a22", fg="#aeb2c0", wraplength=850).pack(anchor="w", padx=22, pady=15)

    def refresh_versions(self):
        if not self.ready(): return
        try:
            self.versions = mcl.utils.get_version_list()
            ids = [x["id"] for x in self.versions]
            self.version_box["values"] = ids
            self.play_version_box["values"] = ids
            if self.version.get() not in ids and ids: self.version.set(ids[0])
            self.status.set(f"Версий найдено: {len(ids)}")
        except Exception as e: messagebox.showerror("Каталог версий", str(e))

    def async_work(self, label, fn):
        def task():
            self.after(0, lambda: self.status.set(label + "…"))
            try:
                fn()
                self.after(0, lambda: self.status.set(label + " — готово"))
                self.after(0, lambda: messagebox.showinfo(APP_NAME, label + " — готово"))
            except Exception as e:
                self.after(0, lambda: self.status.set("Ошибка"))
                self.after(0, lambda: messagebox.showerror("Ошибка", str(e)))
        threading.Thread(target=task, daemon=True).start()

    def install_minecraft(self):
        if not self.ready(): return
        v = self.version.get().strip()
        if v: self.async_work("Установка Minecraft " + v,
            lambda: mcl.install.install_minecraft_version(v, str(GAME)))

    def refresh_fabric(self):
        if not self.ready(): return
        try:
            items = mcl.fabric.get_loader_versions(self.version.get().strip())
            vals = [x["loader"]["version"] for x in items]
            self.fabric_box["values"] = vals
            if vals: self.fabric.set(vals[0])
        except Exception as e: messagebox.showerror("Fabric", str(e))

    def install_fabric(self):
        if not self.ready(): return
        v, loader = self.version.get().strip(), self.fabric.get().strip()
        if v and loader:
            self.async_work("Установка Fabric " + loader,
                lambda: mcl.fabric.install_fabric(v, str(GAME), loader_version=loader))

    def make_file_page(self, p, folder, title):
        self.heading(p, title, "Добавляй и удаляй файлы прямо в игровом профиле.")
        box = tk.Listbox(p, bg="#292c38", fg="white", selectbackground="#b51f3b",
                         borderwidth=0, height=16)
        box.pack(fill="both", expand=True, padx=22, pady=8)
        setattr(self, folder + "_box", box)
        row = tk.Frame(p, bg="#181a22"); row.pack(anchor="w", padx=22, pady=10)
        ttk.Button(row, text="Добавить", command=lambda: self.add_file(folder)).pack(side="left")
        ttk.Button(row, text="Удалить", command=lambda: self.del_file(folder)).pack(side="left", padx=8)
        ttk.Button(row, text="Обновить", command=self.refresh_files).pack(side="left")

    def refresh_files(self):
        for folder in ("mods", "resourcepacks"):
            d = GAME / folder; d.mkdir(parents=True, exist_ok=True)
            lb = getattr(self, folder + "_box", None)
            if lb:
                lb.delete(0, "end")
                for f in sorted(d.iterdir()):
                    if f.is_file(): lb.insert("end", f.name)

    def add_file(self, folder):
        ext = "*.jar" if folder == "mods" else "*.zip"
        path = filedialog.askopenfilename(filetypes=[("Поддерживаемые файлы", ext), ("Все файлы", "*.*")])
        if path:
            try: shutil.copy2(path, GAME / folder / Path(path).name); self.refresh_files()
            except Exception as e: messagebox.showerror("Файл", str(e))

    def del_file(self, folder):
        lb = getattr(self, folder + "_box"); sel = lb.curselection()
        if sel:
            try: (GAME / folder / lb.get(sel[0])).unlink(); self.refresh_files()
            except Exception as e: messagebox.showerror("Файл", str(e))

    def make_optimization(self):
        p = self.t_opt
        self.heading(p, "Профили производительности", "Применяет базовые графические параметры Minecraft к options.txt.")
        self.profile = tk.StringVar(value=self.cfg.get("profile", "Максимальный FPS"))
        ttk.Combobox(p, textvariable=self.profile,
                     values=["Максимальный FPS", "Баланс", "Качество"],
                     state="readonly", width=28).pack(anchor="w", padx=22, pady=8)
        ttk.Button(p, text="Применить профиль", command=self.apply_profile).pack(anchor="w", padx=22, pady=8)
        tk.Label(p, text="Профили меняют дальность прорисовки, симуляцию и частицы. Это не гарантирует прирост FPS на каждом ПК.",
                 bg="#181a22", fg="#aeb2c0", wraplength=850).pack(anchor="w", padx=22, pady=16)

    def apply_profile(self):
        p = self.profile.get()
        settings = {
            "Максимальный FPS": {"renderDistance":"6", "simulationDistance":"4", "particles":"2"},
            "Баланс": {"renderDistance":"10", "simulationDistance":"6", "particles":"1"},
            "Качество": {"renderDistance":"16", "simulationDistance":"10", "particles":"0"}
        }[p]
        f = GAME / "options.txt"; data = {}
        if f.exists():
            for line in f.read_text("utf-8", errors="ignore").splitlines():
                if ":" in line:
                    k, v = line.split(":", 1); data[k] = v
        data.update(settings)
        f.write_text("\n".join(f"{k}:{v}" for k,v in data.items()) + "\n", "utf-8")
        self.cfg["profile"] = p; self.save_cfg()
        messagebox.showinfo(APP_NAME, "Настройки записаны. Некоторые параметры могут отличаться между версиями игры.")

    def make_settings(self):
        p = self.t_settings
        self.heading(p, "Настройки запуска", "Настройки сохраняются в профиле Nova Reweez.")
        row = tk.Frame(p, bg="#181a22"); row.pack(anchor="w", padx=22, pady=8)
        tk.Label(row, text="RAM (ГБ)", bg="#181a22", fg="white").pack(side="left")
        self.ram = tk.IntVar(value=int(self.cfg.get("ram", 4)))
        ttk.Spinbox(row, from_=2, to=8, textvariable=self.ram, width=6).pack(side="left", padx=12)
        row2 = tk.Frame(p, bg="#181a22"); row2.pack(anchor="w", padx=22, pady=8)
        tk.Label(row2, text="Java", bg="#181a22", fg="white").pack(side="left")
        self.java = tk.StringVar(value=self.cfg.get("java", "java"))
        ttk.Entry(row2, textvariable=self.java, width=42).pack(side="left", padx=12)
        ttk.Button(p, text="Сохранить", command=self.save_settings).pack(anchor="w", padx=22, pady=12)
        tk.Label(p, text="Offline-ник подходит только для серверов, которые разрешают offline-mode. Серверы с обязательной авторизацией требуют легитимный аккаунт.",
                 bg="#181a22", fg="#e2b9c0", wraplength=850).pack(anchor="w", padx=22, pady=16)

    def save_settings(self):
        self.cfg.update({"ram": max(2, min(8, int(self.ram.get()))),
                         "java": self.java.get().strip() or "java",
                         "nickname": self.nick.get().strip(),
                         "version": self.play_version.get().strip(),
                         "profile": self.profile.get()})
        self.save_cfg()
        messagebox.showinfo(APP_NAME, "Сохранено.")

    def launch(self):
        if not self.ready(): return
        nick = self.nick.get().strip()
        if not nick or len(nick) > 16 or not nick.replace("_", "").isalnum():
            messagebox.showerror(APP_NAME, "Введи ник длиной 1–16 символов: буквы, цифры или _."); return
        v = self.play_version.get().strip() or self.version.get().strip()
        if not v:
            messagebox.showerror(APP_NAME, "Выбери версию Minecraft."); return
        try:
            self.cfg.update({"nickname": nick, "version": v, "ram": int(self.ram.get()),
                             "java": self.java.get().strip() or "java"})
            self.save_cfg()
            offline_id = str(uuid.uuid3(uuid.NAMESPACE_DNS, "OfflinePlayer:" + nick))
            opts = {"username": nick, "uuid": offline_id, "token": "",
                    "gameDirectory": str(GAME),
                    "jvmArguments": ["-Xms1G", f"-Xmx{self.cfg['ram']}G"]}
            cmd = mcl.command.get_minecraft_command(v, str(GAME), opts)
            java = self.cfg["java"]
            if java != "java":
                cmd[0] = java
            subprocess.Popen(cmd, cwd=str(GAME))
            self.status.set("Игра запускается…")
        except Exception as e:
            messagebox.showerror("Запуск", str(e))

if __name__ == "__main__":
    NovaLauncher().mainloop()
