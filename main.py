import os
import json
import shutil
import subprocess
import threading
import time
import uuid
from pathlib import Path
import customtkinter as ctk
from tkinter import filedialog, messagebox

try:
    import minecraft_launcher_lib as mcl
except ImportError:
    mcl = None

APP_NAME = "NOVA-REWEEZ"
ROOT = Path(os.getenv("APPDATA", str(Path.home()))) / ".nova-reweez"
GAME = ROOT / "instances" / "default"
CONFIG = ROOT / "launcher.json"
LOADERS = {"Vanilla": None, "Fabric": "fabric", "Forge": "forge",
           "NeoForge": "neoforge", "Quilt": "quilt"}

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class NovaLauncher(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1120x760")
        self.minsize(940, 650)
        self.configure(fg_color="#0b0d12")
        ROOT.mkdir(parents=True, exist_ok=True)
        GAME.mkdir(parents=True, exist_ok=True)
        self.cfg = self.read_config()
        self.version_rows = []
        self.version_ids = []
        self.installed_ids = []
        self.busy = False
        self._build_ui()
        self.refresh_versions()
        self.refresh_installed()
        self.refresh_files()

    def read_config(self):
        try:
            return json.loads(CONFIG.read_text("utf-8"))
        except Exception:
            return {"nickname": "Player", "ram": 4, "java": "java",
                    "profile": "Performance", "version": "", "loader": "Vanilla"}

    def save_config(self):
        CONFIG.write_text(json.dumps(self.cfg, ensure_ascii=False, indent=2), "utf-8")

    def _build_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        side = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color="#11141c")
        side.grid(row=0, column=0, sticky="nsew")
        side.grid_propagate(False)
        ctk.CTkLabel(side, text="✦ NOVA", font=("Segoe UI", 27, "bold"),
                     text_color="#ff405c").pack(anchor="w", padx=22, pady=(28, 0))
        ctk.CTkLabel(side, text="REWEEZ  /  JAVA", font=("Segoe UI", 11, "bold"),
                     text_color="#8c93a5").pack(anchor="w", padx=24, pady=(0, 28))
        self.pages = {}
        for label, key in [("Главная", "home"), ("Версии и загрузка", "versions"),
                           ("Моды", "mods"), ("Ресурспаки", "packs"),
                           ("Оптимизация", "opt"), ("Настройки", "settings")]:
            ctk.CTkButton(side, text=label, anchor="w", height=42,
                          fg_color="transparent", hover_color="#242936",
                          text_color="#e8eaf0", command=lambda k=key: self.show_page(k)
                          ).pack(fill="x", padx=12, pady=3)

        ctk.CTkLabel(side, text="NOVA REWEEZ • WINDOWS", text_color="#626a7b",
                     font=("Segoe UI", 9, "bold")).pack(side="bottom", pady=18)

        self.content = ctk.CTkFrame(self, fg_color="#0b0d12", corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew", padx=22, pady=20)
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        self._build_home()
        self._build_versions()
        self._build_files("mods", "mods", "Моды Minecraft", "*.jar")
        self._build_files("packs", "resourcepacks", "Ресурспаки", "*.zip")
        self._build_optimization()
        self._build_settings()
        self.show_page("home")

        footer = ctk.CTkFrame(self, fg_color="#11141c", corner_radius=12, height=58)
        footer.grid(row=1, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 16))
        footer.grid_columnconfigure(0, weight=1)
        self.status = ctk.StringVar(value="Готово к работе")
        ctk.CTkLabel(footer, textvariable=self.status, text_color="#aab1c1"
                     ).grid(row=0, column=0, sticky="w", padx=16, pady=12)
        self.progress = ctk.CTkProgressBar(footer, width=210, progress_color="#ff405c")
        self.progress.grid(row=0, column=1, padx=14, pady=12)
        self.progress.set(0)
        self.eta_label = ctk.CTkLabel(footer, text="Ожидание", text_color="#8c93a5", width=120)
        self.eta_label.grid(row=0, column=2, padx=(0, 12))
        ctk.CTkButton(footer, text="ЗАПУСТИТЬ", width=145, fg_color="#c92745",
                      hover_color="#e43755", command=self.launch).grid(row=0, column=3, padx=12, pady=8)

    def _page_frame(self, key):
        frame = ctk.CTkFrame(self.content, fg_color="#11141c", corner_radius=18)
        self.pages[key] = frame
        return frame

    def _header(self, frame, title, subtitle):
        ctk.CTkLabel(frame, text=title, font=("Segoe UI", 25, "bold"),
                     text_color="#f4f5f8").pack(anchor="w", padx=26, pady=(24, 2))
        ctk.CTkLabel(frame, text=subtitle, font=("Segoe UI", 12),
                     text_color="#8e96a8").pack(anchor="w", padx=27, pady=(0, 18))

    def show_page(self, key):
        for frame in self.pages.values():
            frame.grid_forget()
        self.pages[key].grid(row=0, column=0, sticky="nsew")

    def _build_home(self):
        p = self._page_frame("home")
        self._header(p, "NOVA REWEEZ", "Твой Minecraft Java — в одном месте.")
        hero = ctk.CTkFrame(p, fg_color="#191e2a", corner_radius=16)
        hero.pack(fill="x", padx=24, pady=8)
        ctk.CTkLabel(hero, text="ГОТОВ К ИГРЕ?", font=("Segoe UI", 22, "bold"),
                     text_color="#ff526c").pack(anchor="w", padx=22, pady=(20, 2))
        ctk.CTkLabel(hero, text="Выбери установленную версию и запускай Minecraft напрямую.",
                     text_color="#b1b8c8").pack(anchor="w", padx=22, pady=(0, 18))
        row = ctk.CTkFrame(p, fg_color="transparent")
        row.pack(fill="x", padx=24, pady=14)
        self.nick_var = ctk.StringVar(value=self.cfg.get("nickname", "Player"))
        ctk.CTkLabel(row, text="Игровой ник").pack(side="left", padx=(0, 10))
        ctk.CTkEntry(row, textvariable=self.nick_var, width=220).pack(side="left")
        ctk.CTkButton(row, text="Открыть папку игры", command=lambda: self.open_folder(GAME)
                      ).pack(side="right", padx=4)
        ctk.CTkButton(row, text="Папка versions", command=lambda: self.open_folder(GAME / "versions")
                      ).pack(side="right", padx=4)
        ctk.CTkLabel(p, text="УСТАНОВЛЕННЫЙ ПРОФИЛЬ", text_color="#8e96a8",
                     font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=26, pady=(24, 6))
        self.home_version = ctk.StringVar(value=self.cfg.get("version", ""))
        self.home_combo = ctk.CTkComboBox(p, variable=self.home_version, values=[""],
                                          width=360, command=lambda _v: None)
        self.home_combo.pack(anchor="w", padx=26)
        ctk.CTkButton(p, text="Обновить список установленных версий",
                      command=self.refresh_installed).pack(anchor="w", padx=26, pady=12)
        ctk.CTkLabel(p, text=f"Папка профиля: {GAME}", text_color="#727b8e",
                     wraplength=800).pack(anchor="w", padx=26, pady=20)

    def _build_versions(self):
        p = self._page_frame("versions")
        self._header(p, "Установка версий", "Только стабильные релизы Minecraft — без снапшотов.")
        form = ctk.CTkFrame(p, fg_color="#191e2a", corner_radius=14)
        form.pack(fill="x", padx=24, pady=8)
        self.version_var = ctk.StringVar(value="")
        self.loader_var = ctk.StringVar(value=self.cfg.get("loader", "Fabric"))
        self.loader_version_var = ctk.StringVar(value="Последняя стабильная")
        ctk.CTkLabel(form, text="Версия Minecraft").grid(row=0, column=0, sticky="w", padx=16, pady=(16, 5))
        self.version_combo = ctk.CTkComboBox(form, variable=self.version_var, values=[""], width=220)
        self.version_combo.grid(row=1, column=0, padx=16, pady=(0, 12), sticky="w")
        ctk.CTkLabel(form, text="Загрузчик").grid(row=0, column=1, sticky="w", padx=16, pady=(16, 5))
        self.loader_combo = ctk.CTkComboBox(form, variable=self.loader_var,
             values=list(LOADERS.keys()), width=180, command=lambda _v: self.refresh_loader_versions())
        self.loader_combo.grid(row=1, column=1, padx=16, pady=(0, 12), sticky="w")
        ctk.CTkLabel(form, text="Версия загрузчика").grid(row=0, column=2, sticky="w", padx=16, pady=(16, 5))
        self.loader_combo_version = ctk.CTkComboBox(form, variable=self.loader_version_var,
                                                     values=["Последняя стабильная"], width=220)
        self.loader_combo_version.grid(row=1, column=2, padx=16, pady=(0, 12), sticky="w")
        ctk.CTkButton(form, text="Обновить каталог", command=self.refresh_versions
                      ).grid(row=1, column=3, padx=12)
        ctk.CTkButton(p, text="УСТАНОВИТЬ ВЫБРАННУЮ СБОРКУ", height=44,
                      fg_color="#c92745", hover_color="#e43755",
                      command=self.install_selected).pack(anchor="w", padx=24, pady=18)
        self.install_detail = ctk.CTkLabel(p, text="Подробности загрузки появятся здесь.",
                                            text_color="#aab1c1", justify="left")
        self.install_detail.pack(anchor="w", padx=26, pady=6)
        ctk.CTkLabel(p, text="Оценка оставшегося времени приблизительная и появляется после первых данных о прогрессе.",
                     text_color="#727b8e", wraplength=850).pack(anchor="w", padx=26, pady=14)

    def _build_files(self, key, folder, title, pattern):
        p = self._page_frame(key)
        self._header(p, title, f"Файлы хранятся в {GAME / folder}")
        listing = ctk.CTkTextbox(p, height=330, fg_color="#191e2a",
                                 text_color="#e8eaf0", corner_radius=12)
        listing.pack(fill="both", expand=True, padx=24, pady=8)
        setattr(self, folder + "_list", listing)
        row = ctk.CTkFrame(p, fg_color="transparent")
        row.pack(anchor="w", padx=24, pady=14)
        ctk.CTkButton(row, text="Добавить файл", command=lambda: self.add_file(folder, pattern)
                      ).pack(side="left", padx=(0, 8))
        ctk.CTkButton(row, text="Удалить выбранный", command=lambda: self.delete_file(folder, listing)
                      ).pack(side="left", padx=8)
        ctk.CTkButton(row, text="Открыть папку", command=lambda: self.open_folder(GAME / folder)
                      ).pack(side="left", padx=8)
        ctk.CTkButton(row, text="Обновить", command=self.refresh_files).pack(side="left", padx=8)

    def _build_optimization(self):
        p = self._page_frame("opt")
        self._header(p, "Оптимизация", "Профили меняют реальные параметры options.txt в выбранном игровом профиле.")
        self.profile_var = ctk.StringVar(value=self.cfg.get("profile", "Performance"))
        ctk.CTkComboBox(p, variable=self.profile_var,
            values=["Performance", "Balanced", "Quality"], width=250).pack(anchor="w", padx=26, pady=8)
        ctk.CTkButton(p, text="ПРИМЕНИТЬ ПРОФИЛЬ", command=self.apply_optimization
                      ).pack(anchor="w", padx=26, pady=10)
        desc = ("Performance: дальность 6, симуляция 4, минимум частиц.\n"
                "Balanced: дальность 10, симуляция 6.\n"
                "Quality: дальность 16, симуляция 10.\n\n"
                "Также можно установить совместимые моды оптимизации вручную во вкладке «Моды». "
                "Совместимость модов зависит от версии Minecraft и загрузчика.")
        ctk.CTkLabel(p, text=desc, justify="left", text_color="#aab1c1",
                     wraplength=800).pack(anchor="w", padx=26, pady=18)

    def _build_settings(self):
        p = self._page_frame("settings")
        self._header(p, "Настройки лаунчера", "Параметры запуска и расположение файлов.")
        self.ram_var = ctk.StringVar(value=str(self.cfg.get("ram", 4)))
        self.java_var = ctk.StringVar(value=self.cfg.get("java", "java"))
        ctk.CTkLabel(p, text="Выделение памяти RAM (ГБ)").pack(anchor="w", padx=26, pady=(12, 4))
        ctk.CTkComboBox(p, variable=self.ram_var, values=["2", "3", "4", "5", "6", "7", "8", "10", "12", "16"],
                        width=180).pack(anchor="w", padx=26)
        ctk.CTkLabel(p, text="Путь к Java (или java)").pack(anchor="w", padx=26, pady=(18, 4))
        ctk.CTkEntry(p, textvariable=self.java_var, width=500).pack(anchor="w", padx=26)
        ctk.CTkButton(p, text="Выбрать Java", command=self.pick_java).pack(anchor="w", padx=26, pady=8)
        ctk.CTkButton(p, text="Сохранить настройки", command=self.save_settings
                      ).pack(anchor="w", padx=26, pady=18)
        ctk.CTkButton(p, text="Открыть корневую папку NOVA", command=lambda: self.open_folder(ROOT)
                      ).pack(anchor="w", padx=26, pady=4)

    def ready(self):
        if mcl is None:
            messagebox.showerror(APP_NAME, "Не найдена minecraft-launcher-lib. Переустанови зависимости.")
            return False
        return True

    def refresh_versions(self):
        if not self.ready():
            return
        self.status.set("Получение списка стабильных релизов…")
        def task():
            try:
                rows = mcl.utils.get_version_list()
                ids = [x["id"] for x in rows if x.get("type") == "release"]
                self.version_rows = rows
                self.version_ids = ids
                def done():
                    self.version_combo.configure(values=ids)
                    if ids and self.version_var.get() not in ids:
                        self.version_var.set(ids[0])
                    self.status.set(f"Найдено стабильных релизов: {len(ids)}")
                    self.refresh_loader_versions()
                self.after(0, done)
            except Exception as exc:
                self.after(0, lambda: self.status.set("Не удалось получить каталог"))
                self.after(0, lambda: messagebox.showerror("Каталог", str(exc)))
        threading.Thread(target=task, daemon=True).start()

    def refresh_loader_versions(self):
        if not self.ready():
            return
        name = self.loader_var.get()
        loader_id = LOADERS.get(name)
        if not loader_id:
            self.loader_combo_version.configure(values=["Не требуется"])
            self.loader_version_var.set("Не требуется")
            return
        version = self.version_var.get().strip()
        if not version:
            return
        def task():
            try:
                loader = mcl.mod_loader.get_mod_loader(loader_id)
                values = loader.get_loader_versions(version, True)
                def done():
                    choices = values or ["Нет стабильных версий для этой версии Minecraft"]
                    self.loader_combo_version.configure(values=choices)
                    self.loader_version_var.set(choices[0])
                self.after(0, done)
            except Exception as exc:
                self.after(0, lambda: self.status.set(f"Загрузчик: {exc}"))
        threading.Thread(target=task, daemon=True).start()

    def _progress_callback(self, started):
        def set_status(value):
            self.after(0, lambda: self.status.set(str(value)))
            self.after(0, lambda: self.install_detail.configure(text=str(value)))
        def set_max(value):
            self._progress_max = max(1, int(value or 1))
        def set_progress(value):
            current = max(0, int(value or 0))
            maximum = max(1, getattr(self, "_progress_max", 1))
            fraction = min(1.0, current / maximum)
            elapsed = max(0.1, time.time() - started)
            eta = "расчёт…"
            if fraction > 0.02 and fraction < 1:
                seconds = int(elapsed * (1 - fraction) / fraction)
                eta = f"≈ {seconds // 60}м {seconds % 60}с"
            elif fraction >= 1:
                eta = "почти готово"
            self.after(0, lambda: self.progress.set(fraction))
            self.after(0, lambda: self.eta_label.configure(text=eta))
            self.after(0, lambda: self.install_detail.configure(
                text=f"Загружено/обработано: {current} из {maximum} • {fraction * 100:.0f}%"))
        return {"setStatus": set_status, "setProgress": set_progress, "setMax": set_max}

    def install_selected(self):
        if not self.ready() or self.busy:
            return
        version = self.version_var.get().strip()
        loader_name = self.loader_var.get()
        loader_id = LOADERS.get(loader_name)
        loader_version = self.loader_version_var.get()
        if version not in self.version_ids:
            messagebox.showwarning(APP_NAME, "Выбери стабильную версию Minecraft из каталога.")
            return
        if loader_id and (not loader_version or loader_version.startswith("Нет стабильных")):
            messagebox.showwarning(APP_NAME, "Для этой версии нет выбранной стабильной версии загрузчика.")
            return
        self.busy = True
        self.progress.set(0)
        self.eta_label.configure(text="расчёт…")
        def task():
            started = time.time()
            callback = self._progress_callback(started)
            try:
                self.after(0, lambda: self.status.set("Подготовка установки…"))
                mcl.install.install_minecraft_version(version, str(GAME), callback=callback)
                installed_id = version
                if loader_id:
                    self.after(0, lambda: self.status.set(f"Установка {loader_name}…"))
                    loader = mcl.mod_loader.get_mod_loader(loader_id)
                    installed_id = loader.install(version, str(GAME),
                                                   loader_version=loader_version,
                                                   callback=callback,
                                                   java=self.java_var.get().strip() or None)
                def done():
                    self.busy = False
                    self.progress.set(1)
                    self.eta_label.configure(text="Готово")
                    self.status.set(f"Установка завершена: {installed_id}")
                    self.install_detail.configure(text=f"Готово! Установлен профиль {installed_id}")
                    self.cfg.update({"version": installed_id, "loader": loader_name})
                    self.home_version.set(installed_id)
                    self.save_config()
                    self.refresh_installed()
                    messagebox.showinfo(APP_NAME, f"Установка завершена!\nПрофиль: {installed_id}")
                self.after(0, done)
            except Exception as exc:
                def fail():
                    self.busy = False
                    self.status.set("Ошибка установки")
                    self.eta_label.configure(text="—")
                    messagebox.showerror("Ошибка установки", str(exc))
                self.after(0, fail)
        threading.Thread(target=task, daemon=True).start()

    def refresh_installed(self):
        if not self.ready():
            return
        try:
            data = mcl.utils.get_installed_versions(str(GAME))
            self.installed_ids = [x["id"] for x in data]
            self.home_combo.configure(values=self.installed_ids or ["Нет установленных версий"])
            if self.cfg.get("version") in self.installed_ids:
                self.home_version.set(self.cfg["version"])
            elif self.installed_ids:
                self.home_version.set(self.installed_ids[-1])
        except Exception as exc:
            self.status.set(f"Список профилей: {exc}")

    def launch(self):
        if not self.ready():
            return
        nick = self.nick_var.get().strip()
        if not nick or len(nick) > 16 or not nick.replace("_", "").isalnum():
            messagebox.showwarning(APP_NAME, "Ник: 1–16 символов, латинские буквы, цифры и _.")
            return
        version = self.home_version.get().strip()
        if version not in self.installed_ids:
            messagebox.showwarning(APP_NAME, "Сначала установи и выбери версию.")
            return
        try:
            ram = max(2, min(16, int(self.ram_var.get())))
            self.cfg.update({"nickname": nick, "version": version, "ram": ram,
                             "java": self.java_var.get().strip() or "java"})
            self.save_config()
            offline_uuid = str(uuid.uuid3(uuid.NAMESPACE_DNS, "OfflinePlayer:" + nick))
            options = {"username": nick, "uuid": offline_uuid, "token": "",
                       "gameDirectory": str(GAME),
                       "jvmArguments": ["-Xms1G", f"-Xmx{ram}G"]}
            command = mcl.command.get_minecraft_command(version, str(GAME), options)
            java = self.java_var.get().strip()
            if java and java.lower() != "java":
                command[0] = java
            subprocess.Popen(command, cwd=str(GAME))
            self.status.set(f"Запуск профиля {version}…")
        except Exception as exc:
            messagebox.showerror("Запуск Minecraft", str(exc))

    def apply_optimization(self):
        profile = self.profile_var.get()
        presets = {
            "Performance": {"renderDistance": "6", "simulationDistance": "4",
                            "particles": "2", "entityDistanceScaling": "0.5",
                            "clouds": "false", "mipmapLevels": "0"},
            "Balanced": {"renderDistance": "10", "simulationDistance": "6",
                         "particles": "1", "entityDistanceScaling": "0.75"},
            "Quality": {"renderDistance": "16", "simulationDistance": "10",
                        "particles": "0", "entityDistanceScaling": "1.0"}
        }
        options_file = GAME / "options.txt"
        values = {}
        if options_file.exists():
            for line in options_file.read_text("utf-8", errors="ignore").splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    values[k] = v
        values.update(presets[profile])
        options_file.write_text("\n".join(f"{k}:{v}" for k, v in values.items()) + "\n", "utf-8")
        self.cfg["profile"] = profile
        self.save_config()
        messagebox.showinfo(APP_NAME, f"Профиль {profile} записан в options.txt.\n"
                             "Изменения применятся при следующем запуске игры.")

    def refresh_files(self):
        for folder in ("mods", "resourcepacks"):
            directory = GAME / folder
            directory.mkdir(parents=True, exist_ok=True)
            widget = getattr(self, folder + "_list", None)
            if widget:
                widget.delete("1.0", "end")
                files = sorted(x.name for x in directory.iterdir() if x.is_file())
                widget.insert("1.0", "\n".join(files) if files else "Папка пока пустая.")

    def add_file(self, folder, pattern):
        path = filedialog.askopenfilename(filetypes=[("Поддерживаемые файлы", pattern),
                                                      ("Все файлы", "*.*")])
        if path:
            try:
                target = GAME / folder / Path(path).name
                shutil.copy2(path, target)
                self.refresh_files()
            except Exception as exc:
                messagebox.showerror("Файл", str(exc))

    def delete_file(self, folder, widget):
        try:
            selected = widget.get("insert linestart", "insert lineend").strip()
            if not selected or selected.startswith("Папка"):
                return
            target = GAME / folder / Path(selected).name
            if target.is_file() and messagebox.askyesno("Удалить", f"Удалить {target.name}?"):
                target.unlink()
                self.refresh_files()
        except Exception as exc:
            messagebox.showerror("Файл", str(exc))

    def pick_java(self):
        path = filedialog.askopenfilename(title="Выбери javaw.exe или java.exe",
                                           filetypes=[("Java", "java.exe javaw.exe"), ("Все файлы", "*.*")])
        if path:
            self.java_var.set(path)

    def save_settings(self):
        try:
            self.cfg.update({"ram": max(2, min(16, int(self.ram_var.get()))),
                             "java": self.java_var.get().strip() or "java",
                             "nickname": self.nick_var.get().strip(),
                             "version": self.home_version.get().strip(),
                             "loader": self.loader_var.get(),
                             "profile": self.profile_var.get()})
            self.save_config()
            messagebox.showinfo(APP_NAME, "Настройки сохранены.")
        except ValueError:
            messagebox.showerror(APP_NAME, "Проверь значение RAM.")

    @staticmethod
    def open_folder(path):
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)
        try:
            os.startfile(str(path))
        except Exception as exc:
            messagebox.showerror("Папка", str(exc))


if __name__ == "__main__":
    NovaLauncher().mainloop()
