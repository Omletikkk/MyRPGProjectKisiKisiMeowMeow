import tkinter as tk
from tkinter import messagebox, ttk
import requests

API_URL = "http://127.0.0.1:8000"


# сам игровой клиент, это понятно думаю

class GameClient:
    def __init__(self, root):
        self.root = root
        self.root.title("Текстовая RPG")
        self.root.geometry("600x750")

        self.token = None
        self.headers = {}
        self.current_location = "Деревня"
        self.in_battle = False
        self.enemy_info = {}
        self.char_class = "Неизвестно"
        self.player_level = 1

        self.login_frame = tk.Frame(root)
        self.login_frame.pack(pady=80)
        tk.Label(self.login_frame, text="Текстовая RPG", font=("Arial", 18, "bold")).pack(pady=20)
        tk.Label(self.login_frame, text="Имя:").pack()
        self.entry_name = tk.Entry(self.login_frame, font=("Arial", 12))
        self.entry_name.pack(pady=5)
        tk.Label(self.login_frame, text="Пароль:").pack()
        self.entry_pass = tk.Entry(self.login_frame, font=("Arial", 12), show="*")
        self.entry_pass.pack(pady=5)
        tk.Button(self.login_frame, text="Войти", command=self.login, bg="#cce5ff", width=15).pack(pady=10)
        tk.Button(self.login_frame, text="Создать", command=self.register).pack()

        self.game_frame = tk.Frame(root)
        self.stats_label = tk.Label(self.game_frame, text="", font=("Arial", 11, "bold"))
        self.stats_label.pack(pady=5)
        self.enemy_label = tk.Label(self.game_frame, text="", font=("Arial", 11, "bold"), fg="red")
        self.enemy_label.pack(pady=5)
        self.log_text = tk.Text(self.game_frame, height=16, width=65, state=tk.DISABLED, bg="#f4f4f4",
                                font=("Arial", 10))
        self.log_text.pack(pady=5)
        self.btn_frame = tk.Frame(self.game_frame)
        self.btn_frame.pack(pady=10)

        bottom_frame = tk.Frame(self.game_frame)
        bottom_frame.pack(pady=5)
        tk.Button(bottom_frame, text="Очистить", command=self.clear_log).pack(side=tk.LEFT, padx=2)
        tk.Button(bottom_frame, text="Статы", command=self.show_stats_window, bg="#d4edda").pack(side=tk.LEFT, padx=2)
        tk.Button(bottom_frame, text="🏆 Достижения", command=self.show_achievements, bg="#f8d7da").pack(side=tk.LEFT,
                                                                                                        padx=2)
        tk.Button(bottom_frame, text="🌟 Таланты", command=self.show_talents, bg="#fff3cd").pack(side=tk.LEFT, padx=2)
        tk.Button(bottom_frame, text="🎒 Инвентарь", command=self.show_inventory, bg="#e2e3e5").pack(side=tk.LEFT,
                                                                                                    padx=2)
        tk.Button(bottom_frame, text="Лидеры", command=self.show_leaders, bg="#ffeeba").pack(side=tk.LEFT, padx=2)
        tk.Button(bottom_frame, text="💬 Чат", command=self.open_chat, bg="#d1ecf1").pack(side=tk.LEFT, padx=2)

    def write_log(self, text):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, text + "\n\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def clear_log(self):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)

    def update_ui(self, data):
        self.current_location = data.get('location', "Деревня")
        self.player_level = data.get('level', 1)
        mana = data.get('mana', 0)
        self.stats_label.config(
            text=f"Ур: {self.player_level} | HP: {data.get('hp', 100)} | Мана: {mana} | Золото: {data.get('gold', 0)}")
        self.render_buttons()

    def render_buttons(self):
        for widget in self.btn_frame.winfo_children():
            widget.destroy()

        if self.in_battle:
            self.enemy_label.config(
                text=f"ВРАГ: {self.enemy_info.get('enemy_name')} | HP: {self.enemy_info.get('enemy_hp')}/{self.enemy_info.get('enemy_max_hp')}")
            tk.Button(self.btn_frame, text="Атаки", command=self.render_attack_menu, width=15).grid(row=0, column=0,
                                                                                                    padx=5, pady=5)
            tk.Button(self.btn_frame, text="Инвентарь", command=self.render_inventory_menu, width=15).grid(row=0,
                                                                                                           column=1,
                                                                                                           padx=5,
                                                                                                           pady=5)
            tk.Button(self.btn_frame, text="Зассать (25%)", command=self.do_flee, width=15, bg="#ffcccc").grid(row=1,
                                                                                                               column=0,
                                                                                                               columnspan=2,
                                                                                                               pady=5)
        else:
            self.enemy_label.config(text="")
            if self.current_location == "Деревня":
                tk.Button(self.btn_frame, text="В приключение", command=self.show_zones, width=20, bg="#cce5ff").grid(
                    row=0, column=0, columnspan=2, pady=5)
                tk.Button(self.btn_frame, text="Открыть магазин", command=self.show_shop_window, width=20,
                          bg="#ffeeba").grid(row=1, column=0, columnspan=2, pady=5)
                tk.Button(self.btn_frame, text="Зайти в таверну", command=self.render_tavern_menu, width=20,
                          bg="#d4edda").grid(row=2, column=0, columnspan=2, pady=5)
                tk.Button(self.btn_frame, text="🛠️ Админ-панель", command=self.open_admin_panel, width=20,
                          bg="#ffb3ba").grid(row=3, column=0, columnspan=2, pady=5)
                tk.Button(self.btn_frame, text="🌑 Endless Подземелье", command=self.start_endless, width=20,
                          bg="#d1ecf1").grid(row=4, column=0, columnspan=2, pady=5)
            else:
                tk.Button(self.btn_frame, text="В деревню", command=lambda: self.do_action("go_village"),
                          width=15).grid(row=0, column=0, padx=5)

    def show_zones(self):
        for widget in self.btn_frame.winfo_children():
            widget.destroy()
        tk.Label(self.btn_frame, text="Куда пойдем?", font=("Arial", 11, "italic")).grid(row=0, column=0, columnspan=2,
                                                                                         pady=5)
        zones = [
            {"name": "Лес (фармилка для керри)", "req": 1, "color": "#cce5ff"},
            {"name": "Пещера", "req": 5, "color": "#d1ecf1"},
            {"name": "Руины (тиммейты)", "req": 10, "color": "#ffeeba"},
            {"name": "Болото", "req": 20, "color": "#c3e6cb"},
            {"name": "Вулкан", "req": 30, "color": "#f8d7da"},
            {"name": "Ледяная Бездна", "req": 40, "color": "#bee5eb"},
            {"name": "Забытый Город", "req": 50, "color": "#e2e3e5"}
        ]
        row = 1
        for z in zones:
            if self.player_level >= z["req"]:
                tk.Button(self.btn_frame, text=f"{z['name']} (Ур. {z['req']}+)",
                          command=lambda name=z["name"]: self.do_action("go_forest", name), width=22,
                          bg=z["color"]).grid(row=row, column=0, columnspan=2, pady=2)
            else:
                tk.Button(self.btn_frame, text=f"{z['name']} (Нужен {z['req']} ур.)", state=tk.DISABLED, width=22).grid(
                    row=row, column=0, columnspan=2, pady=2)
            row += 1
        tk.Button(self.btn_frame, text="Назад", command=self.render_buttons, bg="#ffcccc", width=22).grid(row=row,
                                                                                                          column=0,
                                                                                                          columnspan=2,
                                                                                                          pady=10)

    def start_endless(self):
        try:
            res = requests.post(f"{API_URL}/endless/start", headers=self.headers)
            if res.status_code == 200:
                data = res.json()
                self.write_log(data["message"])
                self.enter_battle()
            else:
                messagebox.showerror("Ошибка", res.json().get("detail", "Ошибка"))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Сеть: {e}")

    def show_endless_win_menu(self):
        for widget in self.btn_frame.winfo_children():
            widget.destroy()
        enemy_name = self.enemy_info.get("enemy_name", "")
        title = "🎉 Волна пройдена!"
        if "Тень" in enemy_name: title = "🏆 ТЕМНАЯ ТЕНЬ ПОВЕРЖЕНА!"
        if "Небожитель" in enemy_name: title = "🌟 НЕБОЖИТЕЛЬ ПАЛ! ВЫ - БОГ!"
        tk.Label(self.btn_frame, text=title, font=("Arial", 14, "bold")).grid(row=0, column=0, columnspan=2, pady=10)
        tk.Button(self.btn_frame, text="Следующая волна", command=self.next_endless_wave, width=20, bg="#cce5ff").grid(
            row=1, column=0, columnspan=2, pady=5)
        tk.Button(self.btn_frame, text="Выйти в деревню", command=self.exit_endless, width=20, bg="#ffcccc").grid(row=2,
                                                                                                                  column=0,
                                                                                                                  columnspan=2,
                                                                                                                  pady=5)

    def next_endless_wave(self):
        try:
            res = requests.post(f"{API_URL}/endless/next_wave", headers=self.headers)
            if res.status_code == 200:
                data = res.json()
                self.write_log(data["message"])
                if data.get("boss"):
                    for widget in self.btn_frame.winfo_children():
                        widget.destroy()
                    tk.Label(self.btn_frame, text="⚠️ БОСС", font=("Arial", 14, "bold"), fg="purple").grid(row=0,
                                                                                                           column=0,                                                                                       pady=10)
                    self.write_log(data["text"])
                    tk.Button(self.btn_frame, text="Принять бой", command=self.enter_battle, width=20,
                              bg="#f8d7da").grid(row=1, column=0, columnspan=2, pady=5)
                    tk.Button(self.btn_frame, text="Отказаться (В деревню)", command=self.flee_boss, width=20).grid(
                        row=2, column=0, columnspan=2, pady=5)
                else:
                    self.enter_battle()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Сеть: {e}")

    def exit_endless(self):
        try:
            requests.post(f"{API_URL}/action?action_type=go_village", headers=self.headers)
            self.current_location = "Деревня"
            self.render_buttons()
        except:
            pass

    def flee_boss(self):
        try:
            res = requests.post(f"{API_URL}/endless/flee_boss", headers=self.headers)
            if res.status_code == 200:
                self.write_log(res.json().get("message", ""))
                self.current_location = "Деревня"
                self.render_buttons()
        except:
            pass

    def open_admin_panel(self):
        win = tk.Toplevel(self.root)
        win.title("Админ-панель")
        win.geometry("300x150")
        win.grab_set()
        tk.Label(win, text="Введите секретный код:", font=("Arial", 11)).pack(pady=10)
        entry_code = tk.Entry(win, font=("Arial", 12), show="*")
        entry_code.pack(pady=5)

        def submit():
            code = entry_code.get().strip()
            win.destroy()
            try:
                res = requests.post(f"{API_URL}/admin?code={code}", headers=self.headers)
                if res.status_code == 200:
                    self.write_log(res.json().get("message", "Успех!"))
                    self.update_stats_only()
                else:
                    messagebox.showerror("Ошибка", res.json().get("detail", "Неверный код"))
            except Exception as e:
                messagebox.showerror("Ошибка", f"Сеть: {e}")

        tk.Button(win, text="Активировать", command=submit, bg="#cce5ff").pack(pady=10)

    def show_inventory(self):
        for widget in self.btn_frame.winfo_children():
            widget.destroy()
        tk.Label(self.btn_frame, text="🎒 Инвентарь", font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=2,
                                                                                      pady=5)
        try:
            res = requests.get(f"{API_URL}/inventory", headers=self.headers)
            if res.status_code == 200:
                data = res.json()
                self.write_log(f"🧪 Зелья: HP {data['potions_hp']} | MP {data['potions_mp']}")
                self.write_log(
                    f"⚔️ Оружие: Ур. {data['weapon_lvl']} | 🛡️ Броня: Ур. {data['armor_lvl']} | 💍 Кольцо: Ур. {data['ring_lvl']}")
                row_idx = 1
                if not data.get("artifacts"): self.write_log("У вас пока нет артефактов.")
                for art in data.get("artifacts", []):
                    status = "✅ НАДЕТ" if art["equipped"] else "❌ СНЯТ"
                    stats_str = ", ".join([f"{k}: {v:+d}" for k, v in art["stats"].items()])
                    self.write_log(f"{art['name']} [{status}] ({stats_str})")
                    tk.Button(self.btn_frame, text=f"{'Снять' if art['equipped'] else 'Надеть'} {art['name']}",
                              command=lambda a=art["id"]: self.toggle_artifact(a), width=25).grid(row=row_idx, column=0,
                                                                                                  pady=2)
                    tk.Button(self.btn_frame, text="Разбить (30з)", command=lambda a=art["id"]: self.sell_artifact(a),
                              width=15, bg="#ffcccc").grid(row=row_idx, column=1, pady=2)
                    row_idx += 1
        except Exception as e:
            self.write_log(f"Ошибка: {e}")
        tk.Button(self.btn_frame, text="Назад", command=self.render_buttons, bg="#e2e3e5", width=20).grid(row=row_idx,
                                                                                                          column=0,
                                                                                                          columnspan=2,
                                                                                                          pady=10)

    def toggle_artifact(self, art_id):
        try:
            res = requests.post(f"{API_URL}/inventory/toggle_artifact?art_id={art_id}", headers=self.headers)
            if res.status_code == 200:
                self.write_log(res.json().get("message", ""))
                self.show_inventory()
                self.update_stats_only()
        except:
            pass

    def sell_artifact(self, art_id):
        try:
            res = requests.post(f"{API_URL}/inventory/sell_artifact?art_id={art_id}", headers=self.headers)
            if res.status_code == 200:
                self.write_log(res.json().get("message", ""))
                self.show_inventory()
                self.update_stats_only()
        except:
            pass

    def show_talents(self):
        for widget in self.btn_frame.winfo_children():
            widget.destroy()
        try:
            res = requests.get(f"{API_URL}/stats", headers=self.headers)
            if res.status_code == 200:
                data = res.json()
                self.write_log(f"🌟 Таланты (Свободных очков: {data['talent_points']})")
                self.write_log(f"⚔️ Ветка Войны: {data['talent_war']} (+2 атаки за ур.)")
                self.write_log(f"🛡️ Ветка Защиты: {data['talent_def']} (+20 HP, +1 брони за ур.)")
                tk.Button(self.btn_frame, text="+1 к Войне", command=lambda: self.level_talent("war"), width=20).grid(
                    row=0, column=0, pady=2)
                tk.Button(self.btn_frame, text="+1 к Защите", command=lambda: self.level_talent("def"), width=20).grid(
                    row=0, column=1, pady=2)
                row_idx = 1
                if data['level'] >= 50:
                    tk.Button(self.btn_frame, text="🔄 Перерождение (Сброс до 1 ур.)", command=self.do_rebirth,
                              bg="#f8d7da", width=30).grid(row=row_idx, column=0, columnspan=2, pady=10)
                    row_idx += 1
                else:
                    tk.Label(self.btn_frame, text=f"Перерождение с 50 ур. (Ваш: {data['level']})", fg="gray").grid(
                        row=row_idx, column=0, columnspan=2, pady=5)
                    row_idx += 1
                if data.get("rebirths", 0) > 0:
                    self.write_log(f"🔄 Вы совершили перерождений: {data['rebirths']} (+10% к статам)")
        except:
            pass
        tk.Button(self.btn_frame, text="Назад", command=self.render_buttons, bg="#e2e3e5", width=20).grid(row=row_idx,
                                                                                                          column=0,
                                                                                                          columnspan=2,
                                                                                                          pady=10)

    def level_talent(self, t_type):
        try:
            res = requests.post(f"{API_URL}/level_up_talent?talent_type={t_type}", headers=self.headers)
            if res.status_code == 200:
                self.update_stats_only()
                self.show_talents()
            else:
                messagebox.showwarning("Талант", res.json().get("detail", "Ошибка"))
        except:
            pass

    def do_rebirth(self):
        if not messagebox.askyesno("Перерождение",
                                   "Вы уверены? Уровень сбросится до 1, но вы получите бонус к статам!"): return
        try:
            res = requests.post(f"{API_URL}/rebirth", headers=self.headers)
            if res.status_code == 200:
                self.write_log(res.json().get("message", ""))
                self.update_stats_only()
                self.render_buttons()
        except:
            pass

    def show_leaders(self):
        for widget in self.btn_frame.winfo_children():
            widget.destroy()
        tk.Label(self.btn_frame, text="🏆 Лидеры", font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=4,
                                                                                   pady=5)
        tk.Button(self.btn_frame, text="💰 Богачи", command=lambda: self.load_leaderboard("rich", "золота"),
                  width=12).grid(row=1, column=0, padx=2)
        tk.Button(self.btn_frame, text="💀 Убийцы", command=lambda: self.load_leaderboard("killers", "убийств"),
                  width=12).grid(row=1, column=1, padx=2)
        tk.Button(self.btn_frame, text="🌑 Эндлесс", command=lambda: self.load_leaderboard("endless", "волн"),
                  width=12).grid(row=1, column=3, padx=2)
        tk.Button(self.btn_frame, text="Назад", command=self.render_buttons, bg="#e2e3e5", width=20).grid(row=2,
                                                                                                          column=0,
                                                                                                          columnspan=4,
                                                                                                          pady=10)
        self.load_leaderboard("rich", "золота")

    def load_leaderboard(self, category, val_name):
        self.write_log(f"Топ по {val_name}")
        try:
            res = requests.get(f"{API_URL}/leaderboard/{category}")
            if res.status_code == 200:
                leaders = res.json()["leaders"]
                if not leaders: self.write_log("Пока нет данных..."); return
                for i, u in enumerate(leaders, 1):
                    self.write_log(f"{i}. {u['name']} [{u['char_class']}] (Ур. {u['level']}) — {u['val']} {val_name}")
        except:
            pass

    def show_achievements(self):
        for widget in self.btn_frame.winfo_children():
            widget.destroy()
        tk.Label(self.btn_frame, text="🏆 Достижения", font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=2,
                                                                                       pady=5)
        try:
            res = requests.get(f"{API_URL}/stats", headers=self.headers)
            if res.status_code == 200:
                data = res.json()
                user_achs = {a["name"]: a["desc"] for a in data.get("achievements", [])}
                all_achievements = [
                    ("Начинающий охотник", "Убить 5 монстров"),
                    ("Гроза подземелий", "Убить 20 монстров"),
                    ("Легенда", "Убить 50 монстров"),
                    ("Ветеран", "Достичь 5 уровня"),
                    ("Герой", "Достичь 10 уровня"),
                    ("Мастер оружия", "Купить оружие 3 ур."),
                    ("Танк", "Купить броню 3 ур."),
                    ("Коллекционер", "Купить кольцо 3 ур."),
                    ("Бессмертный", "Совершить перерождение"),
                    ("Убийца Богов", "Победить Небожителя"),
                    ("???", "Вы стали папичем, потратя время в пустую")
                ]
                for name, default_desc in all_achievements:
                    is_unlocked = name in user_achs
                    if is_unlocked:
                        self.write_log(f"✅ {name} ({default_desc})")
                    else:
                        self.write_log(f"🔒 {name} ({default_desc})")
        except:
            pass
        tk.Button(self.btn_frame, text="Назад", command=self.render_buttons, bg="#e2e3e5", width=20).grid(row=2,
                                                                                                          column=0,
                                                                                                          columnspan=2,
                                                                                                          pady=10)

    def open_chest_minigame(self):
        for widget in self.btn_frame.winfo_children():
            widget.destroy()
        tk.Label(self.btn_frame, text="Вы нашли ЧЕСТ!", font=("Arial", 14, "bold")).grid(row=0, column=0,
                                                                                             columnspan=3, pady=10)
        tk.Label(self.btn_frame, text="Угадайте число от 1 до 3:", font=("Arial", 11)).grid(row=1, column=0,
                                                                                            columnspan=3, pady=5)
        self.write_log("Угадайте число от 1 до 3. Угадаете - золото. Нет - вам снесет хп в %!")

        def guess(num):
            try:
                res = requests.post(f"{API_URL}/battle/chest?guess={num}", headers=self.headers)
                if res.status_code == 200:
                    self.write_log(res.json().get("text", ""))
                    self.update_stats_only()
                    self.render_buttons()
            except:
                pass

        tk.Button(self.btn_frame, text="1", command=lambda: guess(1), width=5).grid(row=2, column=0, padx=5)
        tk.Button(self.btn_frame, text="2", command=lambda: guess(2), width=5).grid(row=2, column=1, padx=5)
        tk.Button(self.btn_frame, text="3", command=lambda: guess(3), width=5).grid(row=2, column=2, padx=5)

        def skip():
            self.write_log("Вы решили не рисковать и прошли мимо сундука.")
            self.render_buttons()

        tk.Button(self.btn_frame, text="Пройти мимо", command=skip, bg="#e2e3e5", width=30).grid(row=3, column=0,
                                                                                                 columnspan=3, pady=10)

    def render_tavern_menu(self):
        for widget in self.btn_frame.winfo_children():
            widget.destroy()
        tk.Label(self.btn_frame, text="Вы в таверне (жаль не в доте)", font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=2,
                                                                                         pady=5)
        quest_text = "Нет активных квестов!"
        try:
            res = requests.get(f"{API_URL}/tavern/quest_status", headers=self.headers)
            if res.status_code == 200: quest_text = res.json().get("text", quest_text)
        except:
            pass
        tk.Label(self.btn_frame, text=f"📜 {quest_text}", fg="blue", font=("Arial", 10, "italic")).grid(row=1, column=0,
                                                                                                       columnspan=2,
                                                                                                       pady=5)
        tk.Button(self.btn_frame, text="Снять комнату (5з)", command=self.tavern_rest, width=25).grid(row=2, column=0,
                                                                                                      columnspan=2,
                                                                                                      pady=2)
        tk.Button(self.btn_frame, text="Взять контракт", command=self.tavern_take_quest, width=25).grid(row=3, column=0,
                                                                                                        columnspan=2,
                                                                                                        pady=2)
        tk.Button(self.btn_frame, text="Сдать контракт", command=self.tavern_claim_quest, width=25, bg="#ffeeba").grid(
            row=4, column=0, columnspan=2, pady=2)
        tk.Button(self.btn_frame, text="Выйти", command=self.render_buttons, bg="#ffcccc", width=25).grid(row=5,
                                                                                                          column=0,
                                                                                                          columnspan=2,
                                                                                                          pady=10)

    def tavern_rest(self):
        try:
            res = requests.post(f"{API_URL}/tavern/rest", headers=self.headers)
            if res.status_code == 200:
                data = res.json()
                self.write_log(data.get("message", "Отдохнули"))
                self.update_stats_only()
                self.render_tavern_menu()
            else:
                messagebox.showwarning("Таверна", res.json().get("detail", "Ошибка"))
        except:
            pass

    def tavern_take_quest(self):
        try:
            res = requests.post(f"{API_URL}/tavern/quest", headers=self.headers)
            if res.status_code == 200:
                self.write_log(res.json().get("message", "")); self.render_tavern_menu()
            else:
                messagebox.showwarning("Таверна", res.json().get("detail", "Ошибка"))
        except:
            pass

    def tavern_claim_quest(self):
        try:
            res = requests.post(f"{API_URL}/tavern/claim", headers=self.headers)
            if res.status_code == 200:
                self.write_log(res.json().get("message", "")); self.update_stats_only(); self.render_tavern_menu()
            else:
                messagebox.showwarning("Таверна", res.json().get("detail", "Ошибка"))
        except:
            pass

    def render_inventory_menu(self):
        for widget in self.btn_frame.winfo_children():
            widget.destroy()
        tk.Label(self.btn_frame, text="Что выпить?", font=("Arial", 10, "italic")).grid(row=0, column=0, columnspan=2,
                                                                                        pady=5)
        tk.Button(self.btn_frame, text="Здоровье", command=lambda: self.use_potion("hp"), width=15, bg="#c3e6cb").grid(
            row=1, column=0, padx=5)
        tk.Button(self.btn_frame, text="Мана", command=lambda: self.use_potion("mp"), width=15, bg="#bee5eb").grid(
            row=1, column=1, padx=5)
        tk.Button(self.btn_frame, text="Назад", command=self.render_buttons).grid(row=2, column=0, columnspan=2, pady=5)

    def use_potion(self, potion_type):
        try:
            res = requests.post(f"{API_URL}/battle/use_potion?potion_type={potion_type}", headers=self.headers)
            if res.status_code == 200:
                data = res.json()
                self.write_log(data["text"])
                self.update_stats_only()
                if data.get("battle_over"):
                    self.in_battle = False; self.render_buttons()
                else:
                    self.enter_battle()
        except:
            pass

    def render_attack_menu(self):
        for widget in self.btn_frame.winfo_children():
            widget.destroy()
        row = 0
        if self.char_class == "Мечник":
            tk.Button(self.btn_frame, text="Тяж. удар (20м)", command=lambda: self.do_attack("heavy"), width=14,
                      bg="#f8d7da").grid(row=row, column=0)
            tk.Button(self.btn_frame, text="Обычный удар", command=lambda: self.do_attack("normal"), width=14).grid(
                row=row, column=1)
            tk.Button(self.btn_frame, text="Парирование (20м)", command=lambda: self.do_attack("parry"), width=14,
                      bg="#d1ecf1").grid(row=row, column=2)
        else:
            tk.Button(self.btn_frame, text="Фаербол (15м)", command=lambda: self.do_attack("fireball"), width=14,
                      bg="#f5c6cb").grid(row=row, column=0)
            tk.Button(self.btn_frame, text="Лечение (20м)", command=lambda: self.do_attack("heal"), width=14,
                      bg="#c3e6cb").grid(row=row, column=1)
            tk.Button(self.btn_frame, text="Барьер (20м)", command=lambda: self.do_attack("parry"), width=14,
                      bg="#bee5eb").grid(row=row, column=2)
        row += 1
        if self.player_level >= 5:
            sk1 = "Удар по яйцам (40м)" if self.char_class == "Мечник" else "Пивной шарик (50м)"
            tk.Button(self.btn_frame, text=sk1, command=lambda: self.do_attack("skill1"), width=30, bg="#ffb347").grid(
                row=row, column=0, columnspan=3);
            row += 1
        if self.player_level >= 10:
            sk2 = "Вихрь (60м)" if self.char_class == "Мечник" else "Метеор (80м)"
            tk.Button(self.btn_frame, text=sk2, command=lambda: self.do_attack("skill2"), width=30, bg="#ff8c00").grid(
                row=row, column=0, columnspan=3);
            row += 1
        tk.Button(self.btn_frame, text="Назад", command=self.render_buttons).grid(row=row, column=0, columnspan=3,
                                                                                  pady=5)

    def enter_battle(self):
        try:
            res = requests.get(f"{API_URL}/battle/state", headers=self.headers)
            if res.status_code == 200:
                self.in_battle = True
                self.enemy_info = res.json()
                self.render_buttons()
        except:
            pass

    def do_attack(self, attack_type):
        try:
            res = requests.post(f"{API_URL}/battle/attack?attack_type={attack_type}", headers=self.headers)
            if res.status_code == 200:
                data = res.json()
                self.write_log(data["text"])
                self.update_stats_only()
                if data.get("battle_over"):
                    self.in_battle = False
                    self.render_buttons()
                    if not data.get("player_win"):
                        self.current_location = "Деревня"
                    else:
                        enemy_name = self.enemy_info.get("enemy_name", "")
                        if "Монстр" in enemy_name or "Тень" in enemy_name or "Небожитель" in enemy_name:
                            self.show_endless_win_menu()
                        else:
                            if data.get("chest_found"): self.open_chest_minigame()
                else:
                    self.enter_battle()
        except:
            pass

    def do_flee(self):
        try:
            res = requests.post(f"{API_URL}/battle/flee", headers=self.headers)
            if res.status_code == 200:
                data = res.json()
                self.write_log(data["text"])
                self.update_stats_only()
                if data.get("battle_over"):
                    self.in_battle = False; self.render_buttons()
                else:
                    self.enter_battle()
        except:
            pass

    def update_stats_only(self):
        try:
            res = requests.get(f"{API_URL}/stats", headers=self.headers)
            if res.status_code == 200:
                data = res.json()
                self.char_class = data.get('char_class', "Неизвестно")
                self.player_level = data.get('level', 1)
                self.stats_label.config(
                    text=f"Ур: {self.player_level} | HP: {data.get('hp', 0)}/{data.get('max_hp', 100)} | Мана: {data.get('mana', 0)} | Золото: {data.get('gold', 0)}")
        except:
            pass

    def do_action(self, action_type, zone=""):
        try:
            url = f"{API_URL}/action?action_type={action_type}"
            if zone: url += f"&zone={zone}"
            res = requests.post(url, headers=self.headers)
            if res.status_code == 200:
                data = res.json()
                self.update_ui(data)
                self.write_log(data["text"])
                if action_type == "go_forest": self.enter_battle()
            else:
                messagebox.showerror("Ошибка", res.json().get("detail", "Ошибка"))
        except:
            pass

    def login(self):
        name, password = self.entry_name.get().strip(), self.entry_pass.get().strip()
        if not name or not password: return
        try:
            res = requests.post(f"{API_URL}/login?name={name}&password={password}")
            if res.status_code == 200:
                data = res.json()
                self.token = data["token"]
                self.headers = {"token": self.token}
                self.update_stats_only()
                self.login_frame.pack_forget()
                self.game_frame.pack()
                self.update_ui(data)
                self.write_log(f"Добро пожаловать, {data['name']}!")
            else:
                messagebox.showerror("Ошибка входа", res.json().get("detail", "Ошибка"))
        except:
            messagebox.showerror("Ошибка", "Сервер не запущен!")

    def register(self):
        name, password = self.entry_name.get().strip(), self.entry_pass.get().strip()
        if not name or not password: return
        try:
            res = requests.post(f"{API_URL}/register?name={name}&password={password}")
            if res.status_code == 200:
                messagebox.showinfo("Успех", res.json().get("message", "Создан!"))
            else:
                messagebox.showerror("Ошибка", res.json().get("detail", "Ошибка"))
        except:
            pass

    def show_shop_window(self):
        win = tk.Toplevel(self.root)
        win.title("Магазин")
        win.geometry("450x650")
        win.grab_set()
        tk.Label(win, text="🛒 Магазин", font=("Arial", 16, "bold")).pack(pady=10)
        tk.Button(win, text="Зелье здоровья (50з)", command=lambda: self.buy_item("potion_hp", 0), width=35).pack(
            pady=2)
        tk.Button(win, text="Зелье маны (40з)", command=lambda: self.buy_item("potion_mp", 0), width=35).pack(pady=2)
        w_names = {1: "Посох (+20 маны)", 2: "Посох маг. (+40)",
                   3: "Посох арх. (+60)"} if self.char_class == "Маг" else {1: "Жел. меч (+4 ат)", 2: "Ст. меч (+8 ат)",
                                                                            3: "Клинок др. (+12 ат)"}
        for lvl in [1, 2, 3]:
            price = {1: 150, 2: 400, 3: 1000}[lvl]
            tk.Button(win, text=f"{w_names[lvl]} — {price}з", command=lambda l=lvl: self.buy_item("weapon", l),
                      width=35).pack(pady=2)
        a_names = {1: "Кож. броня (+20 HP)", 2: "Ст. броня (+40 HP)", 3: "Латная (+60 HP)"}
        for lvl in [1, 2, 3]:
            price = {1: 120, 2: 350, 3: 800}[lvl]
            tk.Button(win, text=f"{a_names[lvl]} — {price}з", command=lambda l=lvl: self.buy_item("armor", l),
                      width=35).pack(pady=2)
        tk.Label(win, text="--- Элитное ---", fg="gold", font=("Arial", 10, "bold")).pack(pady=5)
        tk.Button(win, text="🛥️ Яхта (100 000з)", command=lambda: self.buy_item("yacht", 0), width=35,
                  bg="#fff3cd").pack(pady=5)
        tk.Button(win, text="Закрыть", command=win.destroy, bg="#ffcccc").pack(pady=15)

    def buy_item(self, item_type, item_lvl):
        try:
            url = f"{API_URL}/buy?item_type={item_type}&item_lvl={item_lvl}"
            res = requests.post(url, headers=self.headers)
            if res.status_code == 200:
                self.write_log(res.json().get("message", "Куплено!"))
                self.update_stats_only()
            else:
                messagebox.showwarning("Магазин", res.json().get("detail", "Ошибка"))
        except:
            pass

    def show_stats_window(self):
        try:
            res = requests.get(f"{API_URL}/stats", headers=self.headers)
            if res.status_code == 200:
                data = res.json()
                win = tk.Toplevel(self.root)
                win.title("Статы")
                win.geometry("280x380")
                tk.Label(win, text=data.get("name", "Игрок"), font=("Arial", 14, "bold")).pack(pady=5)
                tk.Label(win, text=f"Класс: {data.get('char_class', '?')}", fg="blue").pack()
                tk.Label(win, text=f"Уровень: {data.get('level', 1)}").pack()
                tk.Label(win, text=f"❤️ HP: {data.get('hp', 0)} / {data.get('max_hp', 100)}").pack()
                tk.Label(win, text=f"💧 Мана: {data.get('mana', 0)} / {data.get('max_mana', 50)}").pack()
                tk.Label(win, text=f"⚔️ Атака: {data.get('attack', 10)}").pack()
                tk.Label(win, text=f"🛡️ Защита: {data.get('defense', 0)}").pack()
                tk.Label(win, text=f"💀 Убийств: {data.get('kills', 0)}").pack()
                if data.get("has_god_weapon"):
                    tk.Label(win, text="🌟 ОРУЖИЕ БОГА (Надето)", fg="gold", font=("Arial", 10, "bold")).pack(pady=5)
        except:
            pass

    def open_chat(self):
        chat_win = tk.Toplevel(self.root)
        chat_win.title("Глобальный чат")
        chat_win.geometry("400x450")
        chat_text = tk.Text(chat_win, state=tk.DISABLED, bg="#f9f9f9", font=("Arial", 10))
        chat_text.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        input_frame = tk.Frame(chat_win)
        input_frame.pack(fill=tk.X, padx=10, pady=5)
        entry_msg = tk.Entry(input_frame, font=("Arial", 11))
        entry_msg.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        def send_msg(event=None):
            text = entry_msg.get().strip()
            if not text: return
            try:
                res = requests.post(f"{API_URL}/chat/send?text={text}", headers=self.headers)
                if res.status_code == 200: entry_msg.delete(0, tk.END)
            except:
                pass

        tk.Button(input_frame, text="Отправить", command=send_msg, bg="#cce5ff").pack(side=tk.RIGHT)
        entry_msg.bind("<Return>", send_msg)

        def update_chat():
            try:
                res = requests.get(f"{API_URL}/chat/messages")
                if res.status_code == 200:
                    msgs = res.json()["messages"]
                    chat_text.config(state=tk.NORMAL)
                    chat_text.delete(1.0, tk.END)
                    for m in msgs: chat_text.insert(tk.END, f"[{m['time']}] {m['user']}: {m['text']}\n")
                    chat_text.see(tk.END)
                    chat_text.config(state=tk.DISABLED)
            except:
                pass
            if chat_win.winfo_exists(): chat_win.after(2000, update_chat)

        update_chat()


root = tk.Tk()
app = GameClient(root)
root.mainloop()