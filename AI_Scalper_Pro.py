import customtkinter as ctk
import MetaTrader5 as mt5
import threading
import time
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import winsound
import warnings
import webbrowser
warnings.filterwarnings('ignore')

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class TakePropipsPro(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("⚡ AI Скальпер Pro")
        self.geometry("1350x900")
        self.configure(fg_color="#1a1a2e")
        
        self.connected = False
        self.is_trading = False
        self.is_trained = False
        self.is_backtesting = False
        self.sound_enabled = True
        
        # Модели AI
        self.nn_model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
        self.scaler = StandardScaler()
        self.model_type = "Random Forest"
        
        # ✅ ЕДИНЫЙ СПИСОК ФИЧЕЙ (5 штук)
        self.feature_columns = ['ret', 'ma_f', 'ma_s', 'rsi', 'macd']
        
        self.symbols = ["EURUSD", "GBPUSD", "USDJPY", "USDCAD", "AUDUSD", "XAUUSD"]
        self.timeframes = ["M5", "M15", "M30", "H1", "H4"]
        self.tf_map = {
            "M1": mt5.TIMEFRAME_M1, "M5": mt5.TIMEFRAME_M5, "M15": mt5.TIMEFRAME_M15,
            "M30": mt5.TIMEFRAME_M30, "H1": mt5.TIMEFRAME_H1, "H4": mt5.TIMEFRAME_H4, "D1": mt5.TIMEFRAME_D1
        }
        
        # Параметры торговли
        self.params = {
            "lot": 0.01, "sl_points": 50, "tp_points": 100,
            "min_confidence": 65, "max_positions": 2, "timeframe": "M15"
        }
        
        self.backtest_params = {}
        self.stats = {"trades": 0, "wins": 0, "profit": 0.0}
        
        self.create_ui()
        self.play_startup_sound()
        self.log("🚀 Система инициализирована")
        
    def create_ui(self):
        # ШАПКА
        header = ctk.CTkFrame(self, height=40, fg_color="#16213e", corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        ctk.CTkLabel(header, text="⚡ AI СКАЛЬПЕР PRO", 
                    font=ctk.CTkFont(size=16, weight="bold"), 
                    text_color="#00d4ff").pack(side="left", padx=15, pady=10)
        
        self.model_lbl = ctk.CTkLabel(header, text="🤖 RF", 
                                     font=ctk.CTkFont(size=10), 
                                     text_color="#00d4ff")
        self.model_lbl.pack(side="left", padx=10)
        
        self.sound_btn = ctk.CTkButton(header, text="🔊", 
                                      command=self.toggle_sound, 
                                      fg_color="#0f3460", hover_color="#16213e",
                                      width=40, height=28, font=ctk.CTkFont(size=12))
        self.sound_btn.pack(side="right", padx=5)
        
        self.status_indicator = ctk.CTkLabel(header, text="● ОФФЛАЙН", 
                                            font=ctk.CTkFont(size=11), 
                                            text_color="#ef4444")
        self.status_indicator.pack(side="right", padx=15, pady=10)
        
        # ВКЛАДКИ
        self.tabview = ctk.CTkTabview(self, corner_radius=0, 
                                     fg_color="#16213e", border_color="#0f3460")
        self.tabview.pack(fill="both", expand=True, padx=0, pady=0)
        
        self.tab_dashboard = self.tabview.add(" Дашборд ")
        self.tab_trading = self.tabview.add(" Торговля ")
        self.tab_settings = self.tabview.add(" Настройки ")
        self.tab_backtest = self.tabview.add(" Бэкестинг ")
        self.tab_monitoring = self.tabview.add(" Мониторинг ")
        self.tab_news = self.tabview.add(" 📰 Новости ")
        
        self.create_dashboard_tab()
        self.create_trading_tab()
        self.create_settings_tab()
        self.create_backtest_tab()
        self.create_monitoring_tab()
        self.create_news_tab()
        
    def create_dashboard_tab(self):
        strength_frame = ctk.CTkFrame(self.tab_dashboard, fg_color="#0f3460", corner_radius=6)
        strength_frame.pack(fill="x", padx=10, pady=8)
        
        ctk.CTkLabel(strength_frame, text="💪 СИЛА ВАЛЮТ", 
                    font=ctk.CTkFont(size=11, weight="bold"), 
                    text_color="#00d4ff").pack(pady=5)
        
        container = ctk.CTkFrame(strength_frame, fg_color="transparent")
        container.pack(fill="x", padx=10, pady=5)
        
        currencies = ["USD", "EUR", "GBP", "JPY", "AUD", "CAD", "CHF", "XAU"]
        self.strength_widgets = {}
        
        for curr in currencies:
            curr_frame = ctk.CTkFrame(container, fg_color="#1a1a2e", 
                                     width=90, height=60, corner_radius=4)
            curr_frame.pack(side="left", padx=3, pady=3, expand=True, fill="both")
            
            ctk.CTkLabel(curr_frame, text=curr, font=ctk.CTkFont(size=10, weight="bold"), 
                        text_color="#ffffff").pack(pady=2)
            
            lbl = ctk.CTkLabel(curr_frame, text="50%", font=ctk.CTkFont(size=12, weight="bold"), 
                              text_color="#fbbf24")
            lbl.pack()
            
            self.strength_widgets[curr] = lbl
        
        scanner_frame = ctk.CTkFrame(self.tab_dashboard, fg_color="#0f3460", corner_radius=6)
        scanner_frame.pack(fill="both", expand=True, padx=10, pady=8)
        
        ctk.CTkLabel(scanner_frame, text="📊 СКАНЕР ТРЕНДОВ", 
                    font=ctk.CTkFont(size=11, weight="bold"), 
                    text_color="#00d4ff").pack(pady=5)
        
        header = ctk.CTkFrame(scanner_frame, fg_color="#16213e")
        header.pack(fill="x", padx=5, pady=3)
        
        ctk.CTkLabel(header, text="ПАРА", width=70, font=ctk.CTkFont(size=9, weight="bold"), 
                    text_color="#00d4ff").pack(side="left", padx=2)
        
        for tf in self.timeframes:
            ctk.CTkLabel(header, text=tf, width=45, font=ctk.CTkFont(size=9, weight="bold"), 
                        text_color="#00d4ff").pack(side="left", padx=1)
        
        ctk.CTkLabel(header, text="СИГНАЛ", width=70, font=ctk.CTkFont(size=9, weight="bold"), 
                    text_color="#00d4ff").pack(side="left", padx=2)
        
        self.trend_rows = {}
        for symbol in self.symbols:
            row_frame = ctk.CTkFrame(scanner_frame, fg_color="#1a1a2e")
            row_frame.pack(fill="x", padx=5, pady=1)
            
            ctk.CTkLabel(row_frame, text=symbol, width=70, font=ctk.CTkFont(size=9, weight="bold"), 
                        text_color="#ffffff").pack(side="left", padx=2)
            
            self.trend_rows[symbol] = {}
            for tf in self.timeframes:
                lbl = ctk.CTkLabel(row_frame, text="WAIT", width=45, 
                                  font=ctk.CTkFont(size=8), text_color="#64748b")
                lbl.pack(side="left", padx=1)
                self.trend_rows[symbol][tf] = lbl
            
            sig_lbl = ctk.CTkLabel(row_frame, text="NEUTRAL", width=70, 
                                  font=ctk.CTkFont(size=9, weight="bold"), text_color="#fbbf24")
            sig_lbl.pack(side="left", padx=2)
            self.trend_rows[symbol]["signal"] = sig_lbl
        
        log_frame = ctk.CTkFrame(self.tab_dashboard, fg_color="#0f3460", corner_radius=6, height=140)
        log_frame.pack(fill="x", padx=10, pady=8)
        
        log_header = ctk.CTkFrame(log_frame, fg_color="transparent")
        log_header.pack(fill="x", padx=8, pady=5)
        
        ctk.CTkLabel(log_header, text="📜 ЖУРНАЛ СОБЫТИЙ", 
                    font=ctk.CTkFont(size=11, weight="bold"), 
                    text_color="#00d4ff").pack(side="left")
        
        clear_btn = ctk.CTkButton(log_header, text="Очистить", 
                                 command=self.clear_log, 
                                 fg_color="#ef4444", hover_color="#dc2626",
                                 height=22, width=70, font=ctk.CTkFont(size=9))
        clear_btn.pack(side="right")
        
        self.log_box = ctk.CTkTextbox(log_frame, height=90, 
                                     font=ctk.CTkFont(family="Consolas", size=8),
                                     fg_color="#1a1a2e", text_color="#00ff00")
        self.log_box.pack(fill="both", expand=True, padx=8, pady=(0, 5))
        self.log_box.configure(state="disabled")
        
    def create_trading_tab(self):
        control_frame = ctk.CTkFrame(self.tab_trading, fg_color="#0f3460", corner_radius=6)
        control_frame.pack(fill="x", padx=10, pady=8)
        
        ctk.CTkLabel(control_frame, text="⚡ УПРАВЛЕНИЕ ТОРГОВЛЕЙ", 
                    font=ctk.CTkFont(size=11, weight="bold"), 
                    text_color="#00d4ff").pack(pady=5)
        
        btn_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=10, pady=8)
        
        self.btn_connect = ctk.CTkButton(btn_frame, text="🔌 ПОДКЛЮЧИТЬ MT5", 
                                        command=self.connect_mt5, 
                                        fg_color="#2563eb", hover_color="#1d4ed8", 
                                        height=32, font=ctk.CTkFont(size=10, weight="bold"))
        self.btn_connect.pack(fill="x", pady=3)
        
        self.btn_train = ctk.CTkButton(btn_frame, text="🧠 ОБУЧИТЬ ИИ", 
                                      command=self.train_ai, 
                                      fg_color="#f59e0b", hover_color="#d97706", 
                                      height=32, state="disabled", 
                                      font=ctk.CTkFont(size=10, weight="bold"))
        self.btn_train.pack(fill="x", pady=3)
        
        self.btn_start = ctk.CTkButton(btn_frame, text="▶️ ЗАПУСТИТЬ АВТО", 
                                      command=self.start_auto, 
                                      fg_color="#10b981", hover_color="#059669", 
                                      height=32, state="disabled", 
                                      font=ctk.CTkFont(size=10, weight="bold"))
        self.btn_start.pack(fill="x", pady=3)
        
        self.btn_stop = ctk.CTkButton(btn_frame, text="⏹️ ОСТАНОВИТЬ", 
                                     command=self.stop_auto, 
                                     fg_color="#ef4444", hover_color="#dc2626", 
                                     height=32, state="disabled", 
                                     font=ctk.CTkFont(size=10, weight="bold"))
        self.btn_stop.pack(fill="x", pady=3)
        
        stats_frame = ctk.CTkFrame(self.tab_trading, fg_color="#0f3460", corner_radius=6)
        stats_frame.pack(fill="both", expand=True, padx=10, pady=8)
        
        ctk.CTkLabel(stats_frame, text="📈 СТАТИСТИКА СЧЁТА", 
                    font=ctk.CTkFont(size=11, weight="bold"), 
                    text_color="#00d4ff").pack(pady=5)
        
        stats_container = ctk.CTkFrame(stats_frame, fg_color="#1a1a2e")
        stats_container.pack(fill="both", expand=True, padx=10, pady=8)
        
        self.stats_labels = {
            "balance": ctk.CTkLabel(stats_container, text="Баланс: $0.00", font=ctk.CTkFont(size=10), text_color="#ffffff"),
            "equity": ctk.CTkLabel(stats_container, text="Эквити: $0.00", font=ctk.CTkFont(size=10), text_color="#ffffff"),
            "profit": ctk.CTkLabel(stats_container, text="Прибыль за день: $0.00", font=ctk.CTkFont(size=10), text_color="#ffffff"),
            "trades": ctk.CTkLabel(stats_container, text="Сделок: 0", font=ctk.CTkFont(size=10), text_color="#ffffff"),
            "winrate": ctk.CTkLabel(stats_container, text="Win Rate: 0%", font=ctk.CTkFont(size=10), text_color="#ffffff")
        }
        
        for i, lbl in enumerate(self.stats_labels.values()):
            lbl.pack(anchor="w", padx=15, pady=4)
            
    def create_settings_tab(self):
        settings_frame = ctk.CTkFrame(self.tab_settings, fg_color="#0f3460", corner_radius=6)
        settings_frame.pack(fill="both", expand=True, padx=10, pady=8)
        
        ctk.CTkLabel(settings_frame, text="⚙️ ПАРАМЕТРЫ ТОРГОВЛИ", 
                    font=ctk.CTkFont(size=11, weight="bold"), 
                    text_color="#00d4ff").pack(pady=8)
        
        container = ctk.CTkScrollableFrame(settings_frame, fg_color="#1a1a2e")
        container.pack(fill="both", expand=True, padx=15, pady=15)
        
        row0 = ctk.CTkFrame(container, fg_color="transparent")
        row0.pack(fill="x", pady=6)
        ctk.CTkLabel(row0, text="🤖 Модель AI:", width=140, anchor="w", 
                    font=ctk.CTkFont(size=10), text_color="#ffffff").pack(side="left", padx=10)
        self.setting_model = ctk.CTkComboBox(row0, values=["Random Forest", "XGBoost"], 
                                            width=120, height=28, font=ctk.CTkFont(size=10))
        self.setting_model.set("Random Forest")
        self.setting_model.pack(side="left", padx=10)
        
        row0b = ctk.CTkFrame(container, fg_color="transparent")
        row0b.pack(fill="x", pady=6)
        ctk.CTkLabel(row0b, text="📊 Таймфрейм:", width=140, anchor="w", 
                    font=ctk.CTkFont(size=10), text_color="#ffffff").pack(side="left", padx=10)
        self.setting_tf = ctk.CTkComboBox(row0b, values=["M5", "M15", "M30", "H1", "H4"], 
                                         width=120, height=28, font=ctk.CTkFont(size=10))
        self.setting_tf.set("M15")
        self.setting_tf.pack(side="left", padx=10)
        
        rows = [
            ("Размер лота:", "setting_lot", "0.01"),
            ("Стоп-лосс (пункты):", "setting_sl", "50"),
            ("Тейк-профит (пункты):", "setting_tp", "100"),
            ("Мин. уверенность (%):", "setting_confidence", "65"),
            ("Макс. позиций:", "setting_max_pos", "2")
        ]
        
        self.setting_widgets = {}
        for i, (label, key, default) in enumerate(rows):
            row_frame = ctk.CTkFrame(container, fg_color="transparent")
            row_frame.pack(fill="x", pady=6)
            ctk.CTkLabel(row_frame, text=label, width=140, anchor="w", 
                        font=ctk.CTkFont(size=10), text_color="#ffffff").pack(side="left", padx=10)
            entry = ctk.CTkEntry(row_frame, width=120, height=28, font=ctk.CTkFont(size=10))
            entry.insert(0, default)
            entry.pack(side="left", padx=10)
            self.setting_widgets[key] = entry
        
        self.btn_apply_settings = ctk.CTkButton(settings_frame, text="💾 ПРИМЕНИТЬ НАСТРОЙКИ", 
                                               command=self.apply_settings, 
                                               fg_color="#10b981", hover_color="#059669",
                                               height=32, font=ctk.CTkFont(size=10, weight="bold"))
        self.btn_apply_settings.pack(fill="x", padx=15, pady=10)
        
        self.settings_info = ctk.CTkLabel(settings_frame, text="", 
                                         font=ctk.CTkFont(size=9), text_color="#94a3b8")
        self.settings_info.pack(pady=(0, 10))
        self.update_settings_info()
        
    def create_backtest_tab(self):
        backtest_frame = ctk.CTkFrame(self.tab_backtest, fg_color="#0f3460", corner_radius=6)
        backtest_frame.pack(fill="both", expand=True, padx=10, pady=8)
        
        ctk.CTkLabel(backtest_frame, text="📈 ДВИЖОК БЭКЕСТИНГА", 
                    font=ctk.CTkFont(size=11, weight="bold"), 
                    text_color="#00d4ff").pack(pady=8)
        
        settings_scroll = ctk.CTkScrollableFrame(backtest_frame, fg_color="#1a1a2e", corner_radius=6)
        settings_scroll.pack(fill="both", expand=True, padx=15, pady=10)
        
        ctk.CTkLabel(settings_scroll, text="📊 ТАЙМФРЕЙМ", 
                    font=ctk.CTkFont(size=10, weight="bold"), 
                    text_color="#00d4ff").pack(anchor="w", padx=10, pady=(10, 5))
        
        row_tf = ctk.CTkFrame(settings_scroll, fg_color="transparent")
        row_tf.pack(fill="x", pady=4, padx=10)
        ctk.CTkLabel(row_tf, text="Таймфрейм:", width=140, anchor="w", 
                    font=ctk.CTkFont(size=9), text_color="#ffffff").pack(side="left")
        self.bt_tf = ctk.CTkComboBox(row_tf, values=["M1", "M5", "M15", "M30", "H1", "H4", "D1"], 
                                    width=100, height=26, font=ctk.CTkFont(size=9))
        self.bt_tf.set("M15")
        self.bt_tf.pack(side="left")
        
        ctk.CTkLabel(settings_scroll, text="📅 БАЗОВЫЕ НАСТРОЙКИ", 
                    font=ctk.CTkFont(size=10, weight="bold"), 
                    text_color="#00d4ff").pack(anchor="w", padx=10, pady=(15, 5))
        
        rows_basic = [
            ("Период (дней):", "bt_days", "90"),
            ("Символ:", "bt_symbol", "EURUSD"),
            ("Начальный баланс ($):", "bt_balance", "100")
        ]
        
        self.bt_widgets = {}
        for label, key, default in rows_basic:
            row_frame = ctk.CTkFrame(settings_scroll, fg_color="transparent")
            row_frame.pack(fill="x", pady=4, padx=10)
            ctk.CTkLabel(row_frame, text=label, width=140, anchor="w", 
                        font=ctk.CTkFont(size=9), text_color="#ffffff").pack(side="left")
            entry = ctk.CTkEntry(row_frame, width=100, height=26, font=ctk.CTkFont(size=9))
            entry.insert(0, default)
            entry.pack(side="left")
            self.bt_widgets[key] = entry
        
        ctk.CTkLabel(settings_scroll, text="💰 НАСТРОЙКИ ТОРГОВЛИ", 
                    font=ctk.CTkFont(size=10, weight="bold"), 
                    text_color="#00d4ff").pack(anchor="w", padx=10, pady=(15, 5))
        
        rows_trade = [
            ("Размер лота:", "bt_lot", "0.01"),
            ("Стоп-лосс (пункты):", "bt_sl", "50"),
            ("Тейк-профит (пункты):", "bt_tp", "100"),
            ("Мин. уверенность (%):", "bt_confidence", "65")
        ]
        
        for label, key, default in rows_trade:
            row_frame = ctk.CTkFrame(settings_scroll, fg_color="transparent")
            row_frame.pack(fill="x", pady=4, padx=10)
            ctk.CTkLabel(row_frame, text=label, width=140, anchor="w", 
                        font=ctk.CTkFont(size=9), text_color="#ffffff").pack(side="left")
            entry = ctk.CTkEntry(row_frame, width=100, height=26, font=ctk.CTkFont(size=9))
            entry.insert(0, default)
            entry.pack(side="left")
            self.bt_widgets[key] = entry
        
        ctk.CTkLabel(settings_scroll, text="📉 РИСКИ И КОМИССИИ", 
                    font=ctk.CTkFont(size=10, weight="bold"), 
                    text_color="#00d4ff").pack(anchor="w", padx=10, pady=(15, 5))
        
        rows_risk = [
            ("Комиссия ($ за лот):", "bt_commission", "0.0"),
            ("Спред (пункты):", "bt_spread", "1.0"),
            ("Макс. позиций:", "bt_max_pos", "2")
        ]
        
        for label, key, default in rows_risk:
            row_frame = ctk.CTkFrame(settings_scroll, fg_color="transparent")
            row_frame.pack(fill="x", pady=4, padx=10)
            ctk.CTkLabel(row_frame, text=label, width=140, anchor="w", 
                        font=ctk.CTkFont(size=9), text_color="#ffffff").pack(side="left")
            entry = ctk.CTkEntry(row_frame, width=100, height=26, font=ctk.CTkFont(size=9))
            entry.insert(0, default)
            entry.pack(side="left")
            self.bt_widgets[key] = entry
        
        self.btn_backtest = ctk.CTkButton(backtest_frame, text="🚀 ЗАПУСТИТЬ ТЕСТ", 
                                         command=self.run_backtest, 
                                         fg_color="#8b5cf6", hover_color="#7c3aed",
                                         height=36, state="disabled", 
                                         font=ctk.CTkFont(size=11, weight="bold"))
        self.btn_backtest.pack(fill="x", padx=15, pady=10)
        
        self.btn_reset_bt = ctk.CTkButton(backtest_frame, text="🔄 СБРОСИТЬ НАСТРОЙКИ", 
                                         command=self.reset_backtest_settings, 
                                         fg_color="#64748b", hover_color="#475569",
                                         height=32, font=ctk.CTkFont(size=10, weight="bold"))
        self.btn_reset_bt.pack(fill="x", padx=15, pady=(0, 10))
        
        self.backtest_results = ctk.CTkTextbox(backtest_frame, height=280, 
                                              font=ctk.CTkFont(family="Consolas", size=8),
                                              fg_color="#1a1a2e", text_color="#00ff00")
        self.backtest_results.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        self.backtest_results.configure(state="disabled")
        
    def create_monitoring_tab(self):
        positions_frame = ctk.CTkFrame(self.tab_monitoring, fg_color="#0f3460", corner_radius=6)
        positions_frame.pack(fill="x", padx=10, pady=8)
        
        ctk.CTkLabel(positions_frame, text="📊 АКТИВНЫЕ ПОЗИЦИИ", 
                    font=ctk.CTkFont(size=11, weight="bold"), 
                    text_color="#00d4ff").pack(pady=5)
        
        self.positions_table = ctk.CTkTextbox(positions_frame, height=120, 
                                             font=ctk.CTkFont(family="Consolas", size=8),
                                             fg_color="#1a1a2e", text_color="#ffffff")
        self.positions_table.pack(fill="x", padx=10, pady=(0, 8))
        self.positions_table.configure(state="disabled")
        
        pl_frame = ctk.CTkFrame(self.tab_monitoring, fg_color="#0f3460", corner_radius=6)
        pl_frame.pack(fill="x", padx=10, pady=8)
        
        ctk.CTkLabel(pl_frame, text="📈 P/L ЗА ДЕНЬ", 
                    font=ctk.CTkFont(size=11, weight="bold"), 
                    text_color="#00d4ff").pack(pady=5)
        
        self.pl_label = ctk.CTkLabel(pl_frame, text="$0.00", 
                                    font=ctk.CTkFont(size=28, weight="bold"), 
                                    text_color="#10b981")
        self.pl_label.pack(pady=5)
        
        self.pl_bar = ctk.CTkProgressBar(pl_frame, height=8, 
                                        progress_color="#10b981", fg_color="#1a1a2e")
        self.pl_bar.pack(padx=20, pady=5)
        self.pl_bar.set(0)
        
        history_frame = ctk.CTkFrame(self.tab_monitoring, fg_color="#0f3460", corner_radius=6)
        history_frame.pack(fill="both", expand=True, padx=10, pady=8)
        
        ctk.CTkLabel(history_frame, text="📋 ИСТОРИЯ СДЕЛОК", 
                    font=ctk.CTkFont(size=11, weight="bold"), 
                    text_color="#00d4ff").pack(pady=5)
        
        self.trades_history = ctk.CTkTextbox(history_frame, height=180, 
                                            font=ctk.CTkFont(family="Consolas", size=8),
                                            fg_color="#1a1a2e", text_color="#ffffff")
        self.trades_history.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        self.trades_history.configure(state="disabled")
    
    # 📰 ПРОСТАЯ ВКЛАДКА НОВОСТЕЙ (только кнопка)
    def create_news_tab(self):
        """📰 ПРОСТАЯ ПАНЕЛЬ НОВОСТЕЙ"""
        news_frame = ctk.CTkFrame(self.tab_news, fg_color="#0f3460", corner_radius=6)
        news_frame.pack(fill="both", expand=True, padx=10, pady=8)
        
        # Заголовок
        header = ctk.CTkFrame(news_frame, fg_color="transparent")
        header.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(header, text="📰 ЭКОНОМИЧЕСКИЙ КАЛЕНДАРЬ", 
                    font=ctk.CTkFont(size=14, weight="bold"), 
                    text_color="#00d4ff").pack(side="left")
        
        # Кнопки
        btn_frame = ctk.CTkFrame(news_frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=10, pady=10)
        
        browser_btn = ctk.CTkButton(btn_frame, text="🌐 Открыть Investing.com", 
                                   command=self.open_investing_calendar, 
                                   fg_color="#2563eb", hover_color="#1d4ed8",
                                   height=45, font=ctk.CTkFont(size=12, weight="bold"))
        browser_btn.pack(side="left", padx=10)
        
        ff_btn = ctk.CTkButton(btn_frame, text="🌐 Открыть ForexFactory", 
                              command=self.open_forexfactory, 
                              fg_color="#64748b", hover_color="#475569",
                              height=45, font=ctk.CTkFont(size=12, weight="bold"))
        ff_btn.pack(side="left", padx=10)
        
        # Информация
        info_frame = ctk.CTkFrame(news_frame, fg_color="#1a1a2e", corner_radius=6)
        info_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(info_frame, text="💡 Экономический календарь", 
                    font=ctk.CTkFont(size=13, weight="bold"), 
                    text_color="#00d4ff").pack(pady=10)
        
        ctk.CTkLabel(info_frame, text="Откройте один из календарей выше для просмотра:\n\n"
                    "📅 Investing.com - полный экономический календарь\n"
                    "📅 ForexFactory - популярный календарь новостей\n\n"
                    "⚠️ Важные новости могут вызывать волатильность рынка!\n"
                    "Рекомендуется закрывать позиции перед важными событиями.", 
                    font=ctk.CTkFont(size=11), 
                    text_color="#94a3b8", justify="center").pack(pady=20)
        
        self.news_status = ctk.CTkLabel(news_frame, text="", 
                                       font=ctk.CTkFont(size=9), text_color="#10b981")
        self.news_status.pack(pady=5)
    
    def open_investing_calendar(self):
        """🌐 Открыть Investing.com"""
        url = "https://ru.investing.com/economic-calendar/"
        webbrowser.open(url)
        self.log(f"🌐 Investing.com открыт: {url}")
    
    def open_forexfactory(self):
        """🌐 Открыть ForexFactory"""
        url = "https://www.forexfactory.com/calendar.php"
        webbrowser.open(url)
        self.log(f"🌐 ForexFactory открыт: {url}")
    
    # 🔊 ЗВУКОВЫЕ ФУНКЦИИ
    def toggle_sound(self):
        self.sound_enabled = not self.sound_enabled
        if self.sound_enabled:
            self.sound_btn.configure(text="🔊", fg_color="#0f3460")
            self.play_enable_sound()
        else:
            self.sound_btn.configure(text="🔇", fg_color="#374151")
            self.log("🔇 Звук выключен")
    
    def play_sound(self, frequency=1000, duration=150):
        if self.sound_enabled:
            try:
                winsound.Beep(frequency, duration)
            except:
                pass
    
    def play_startup_sound(self):
        if self.sound_enabled:
            try:
                winsound.Beep(800, 100)
                time.sleep(0.05)
                winsound.Beep(1000, 150)
            except:
                pass
    
    def play_enable_sound(self):
        if self.sound_enabled:
            try:
                winsound.Beep(1200, 100)
                winsound.Beep(1500, 150)
            except:
                pass
    
    def play_trade_sound(self):
        if self.sound_enabled:
            try:
                winsound.Beep(600, 100)
                time.sleep(0.05)
                winsound.Beep(800, 150)
                time.sleep(0.05)
                winsound.Beep(1000, 200)
            except:
                pass
    
    def play_ai_trained_sound(self):
        if self.sound_enabled:
            try:
                winsound.Beep(500, 100)
                time.sleep(0.05)
                winsound.Beep(700, 100)
                time.sleep(0.05)
                winsound.Beep(900, 100)
                time.sleep(0.05)
                winsound.Beep(1100, 200)
            except:
                pass
    
    def play_trading_start_sound(self):
        if self.sound_enabled:
            try:
                winsound.Beep(800, 150)
                time.sleep(0.05)
                winsound.Beep(1000, 200)
            except:
                pass
    
    def play_trading_stop_sound(self):
        if self.sound_enabled:
            try:
                winsound.Beep(1000, 200)
                time.sleep(0.05)
                winsound.Beep(800, 150)
            except:
                pass
    
    def play_error_sound(self):
        if self.sound_enabled:
            try:
                winsound.Beep(300, 200)
                time.sleep(0.1)
                winsound.Beep(250, 300)
            except:
                pass
    
    def play_profit_sound(self):
        if self.sound_enabled:
            try:
                winsound.Beep(1000, 100)
                time.sleep(0.05)
                winsound.Beep(1200, 100)
                time.sleep(0.05)
                winsound.Beep(1400, 150)
            except:
                pass
    
    def clear_log(self):
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")
        
    def log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        if hasattr(self, 'log_box'):
            self.log_box.configure(state="normal")
            self.log_box.insert("end", f"[{timestamp}] {message}\n")
            self.log_box.see("end")
            self.log_box.configure(state="disabled")
        print(f"[{timestamp}] {message}")
        
    def apply_settings(self):
        try:
            self.params["lot"] = float(self.setting_widgets["setting_lot"].get())
            self.params["sl_points"] = int(self.setting_widgets["setting_sl"].get())
            self.params["tp_points"] = int(self.setting_widgets["setting_tp"].get())
            self.params["min_confidence"] = float(self.setting_widgets["setting_confidence"].get())
            self.params["max_positions"] = int(self.setting_widgets["setting_max_pos"].get())
            self.params["timeframe"] = self.setting_tf.get()
            self.model_type = self.setting_model.get()
            
            if self.params["lot"] < 0.01:
                self.params["lot"] = 0.01
            if self.params["min_confidence"] < 50:
                self.params["min_confidence"] = 50
            
            self.model_lbl.configure(text=f"🤖 {self.model_type[:2]}")
            self.update_settings_info()
            self.log(f"✅ Настройки применены | Модель: {self.model_type}")
            self.play_enable_sound()
            
        except Exception as e:
            self.log(f"❌ Ошибка настроек: {e}")
            self.play_error_sound()
            
    def reset_backtest_settings(self):
        self.bt_tf.set("M15")
        self.bt_widgets["bt_days"].delete(0, "end"); self.bt_widgets["bt_days"].insert(0, "90")
        self.bt_widgets["bt_symbol"].delete(0, "end"); self.bt_widgets["bt_symbol"].insert(0, "EURUSD")
        self.bt_widgets["bt_balance"].delete(0, "end"); self.bt_widgets["bt_balance"].insert(0, "100")
        self.bt_widgets["bt_lot"].delete(0, "end"); self.bt_widgets["bt_lot"].insert(0, "0.01")
        self.bt_widgets["bt_sl"].delete(0, "end"); self.bt_widgets["bt_sl"].insert(0, "50")
        self.bt_widgets["bt_tp"].delete(0, "end"); self.bt_widgets["bt_tp"].insert(0, "100")
        self.bt_widgets["bt_confidence"].delete(0, "end"); self.bt_widgets["bt_confidence"].insert(0, "65")
        self.bt_widgets["bt_commission"].delete(0, "end"); self.bt_widgets["bt_commission"].insert(0, "0.0")
        self.bt_widgets["bt_spread"].delete(0, "end"); self.bt_widgets["bt_spread"].insert(0, "1.0")
        self.bt_widgets["bt_max_pos"].delete(0, "end"); self.bt_widgets["bt_max_pos"].insert(0, "2")
        self.log("🔄 Настройки бэкестинга сброшены")
        self.play_enable_sound()
            
    def update_settings_info(self):
        info = (f"Лот: {self.params['lot']} | SL: {self.params['sl_points']} | "
                f"TP: {self.params['tp_points']} | Уверенность: {self.params['min_confidence']}% | "
                f"Таймфрейм: {self.params['timeframe']} | Модель: {self.model_type[:2]}")
        self.settings_info.configure(text=info)
    
    # 📊 ИНДИКАТОРЫ
    def calculate_indicators(self, df):
        df['ret'] = df['close'].pct_change()
        df['ma_f'] = df['close'].rolling(9).mean()
        df['ma_s'] = df['close'].rolling(21).mean()
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        exp1 = df['close'].ewm(span=12, adjust=False).mean()
        exp2 = df['close'].ewm(span=26, adjust=False).mean()
        df['macd'] = exp1 - exp2
        return df
        
    def update_monitoring(self):
        try:
            positions = mt5.positions_get()
            self.positions_table.configure(state="normal")
            self.positions_table.delete("1.0", "end")
            
            if positions:
                self.positions_table.insert("end", f"{'Символ':<8} {'Тип':<5} {'Лот':<5} {'Цена':<9} {'P/L':<8}\n")
                self.positions_table.insert("end", "─" * 40 + "\n")
                total_pl = 0
                for pos in positions:
                    pos_type = "BUY" if pos.type == mt5.POSITION_TYPE_BUY else "SELL"
                    pl = pos.profit + pos.swap
                    total_pl += pl
                    self.positions_table.insert("end", f"{pos.symbol:<8} {pos_type:<5} {pos.volume:<5.2f} {pos.price_open:<9.5f} ${pl:<8.2f}\n")
                self.positions_table.insert("end", "─" * 40 + "\n")
                self.positions_table.insert("end", f"{'Общий P/L':<29} ${total_pl:.2f}\n")
            else:
                self.positions_table.insert("end", "Нет активных позиций\n")
            self.positions_table.configure(state="disabled")
            
            today = datetime.now().replace(hour=0, minute=0, second=0)
            history = mt5.history_deals_get(today, datetime.now())
            if history:
                daily_pl = sum(deal.profit for deal in history if deal.profit != 0)
                self.pl_label.configure(text=f"${daily_pl:.2f}", text_color="#10b981" if daily_pl >= 0 else "#ef4444")
                progress = min(abs(daily_pl) / 500, 1.0)
                self.pl_bar.set(progress)
            
            self.trades_history.configure(state="normal")
            self.trades_history.delete("1.0", "end")
            if history:
                recent = sorted(history, key=lambda x: x.time, reverse=True)[:5]
                self.trades_history.insert("end", f"{'Время':<10} {'Символ':<7} {'Тип':<5} {'P/L':<8}\n")
                self.trades_history.insert("end", "─" * 35 + "\n")
                for deal in recent:
                    if deal.profit != 0:
                        time_str = datetime.fromtimestamp(deal.time).strftime("%H:%M:%S")
                        pos_type = "BUY" if deal.type == mt5.DEAL_TYPE_BUY else "SELL"
                        self.trades_history.insert("end", f"{time_str:<10} {deal.symbol:<7} {pos_type:<5} ${deal.profit:<8.2f}\n")
            else:
                self.trades_history.insert("end", "Нет сделок за сегодня\n")
            self.trades_history.configure(state="disabled")
        except:
            pass
        
    def connect_mt5(self):
        self.log("Подключение к MT5...")
        if mt5.initialize():
            self.connected = True
            self.btn_connect.configure(text="✅ ПОДКЛЮЧЕНО", fg_color="#10b981")
            self.btn_train.configure(state="normal")
            self.btn_backtest.configure(state="normal")
            self.status_indicator.configure(text="● ОНЛАЙН", text_color="#10b981")
            self.log("✅ Подключено к MT5")
            self.play_enable_sound()
            acc_info = mt5.account_info()
            if acc_info:
                self.stats_labels["balance"].configure(text=f"Баланс: ${acc_info.balance:.2f}")
                self.stats_labels["equity"].configure(text=f"Эквити: ${acc_info.equity:.2f}")
        else:
            self.log(f"❌ Ошибка: {mt5.last_error()}")
            self.play_error_sound()
            
    def train_ai(self):
        self.log(f"Обучение модели {self.model_type}...")
        self.btn_train.configure(state="disabled")
        
        def worker():
            try:
                X_list, y_list = [], []
                tf = self.tf_map.get(self.params["timeframe"], mt5.TIMEFRAME_M15)
                self.feature_columns = ['ret', 'ma_f', 'ma_s', 'rsi', 'macd']
                
                for symbol in self.symbols:
                    rates = mt5.copy_rates_from_pos(symbol, tf, 0, 500)
                    if rates is None or len(rates) < 100:
                        continue
                    df = pd.DataFrame(rates)
                    df = self.calculate_indicators(df)
                    df['target'] = (df['close'].shift(-10) > df['close']).astype(int)
                    df.dropna(inplace=True)
                    if len(df) > 50:
                        X = df[self.feature_columns].values
                        y = df['target'].values
                        X_list.extend(X)
                        y_list.extend(y)
                
                if len(X_list) > 200:
                    X = self.scaler.fit_transform(np.array(X_list))
                    y = np.array(y_list)
                    
                    if self.model_type == "Random Forest":
                        self.nn_model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
                        self.nn_model.fit(X, y)
                        acc = self.nn_model.score(X, y)
                    else:
                        try:
                            from xgboost import XGBClassifier
                            self.nn_model = XGBClassifier(n_estimators=100, max_depth=6, random_state=42)
                            self.nn_model.fit(X, y)
                            acc = self.nn_model.score(X, y)
                            self.log("✅ XGBoost используется!")
                        except:
                            self.nn_model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
                            self.nn_model.fit(X, y)
                            acc = self.nn_model.score(X, y)
                            self.log("⚠️ XGBoost не найден, используется RF")
                    
                    self.is_trained = True
                    self.btn_start.configure(state="normal")
                    self.btn_backtest.configure(state="normal")
                    self.log(f"✅ ИИ обучен! Точность: {acc:.1%} | Фичи: {len(self.feature_columns)}")
                    self.play_ai_trained_sound()
                else:
                    self.log("❌ Недостаточно данных")
                    self.play_error_sound()
            except Exception as e:
                self.log(f"❌ Ошибка: {e}")
                self.play_error_sound()
            finally:
                self.btn_train.configure(state="normal")
        
        threading.Thread(target=worker, daemon=True).start()
        
    def start_auto(self):
        if not self.is_trained:
            self.log("⚠️ Сначала обучите ИИ!")
            self.play_error_sound()
            return
        self.is_trading = True
        self.btn_start.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        self.status_indicator.configure(text="● ТОРГОВЛЯ", text_color="#fbbf24")
        self.log("🚀 Авто-торговля запущена")
        self.play_trading_start_sound()
        threading.Thread(target=self.auto_loop, daemon=True).start()
        
    def stop_auto(self):
        self.is_trading = False
        self.btn_start.configure(state="normal")
        self.btn_stop.configure(state="disabled")
        self.status_indicator.configure(text="● ОНЛАЙН", text_color="#10b981")
        self.log("⏹️ Торговля остановлена")
        self.play_trading_stop_sound()
        
    def run_backtest(self):
        if not self.is_trained:
            self.log("⚠️ Сначала обучите ИИ!")
            self.play_error_sound()
            return
        try:
            self.backtest_params["tf"] = self.bt_tf.get()
            self.backtest_params["days"] = int(self.bt_widgets["bt_days"].get())
            self.backtest_params["symbol"] = self.bt_widgets["bt_symbol"].get().upper()
            self.backtest_params["initial_balance"] = float(self.bt_widgets["bt_balance"].get())
            self.backtest_params["lot"] = float(self.bt_widgets["bt_lot"].get())
            self.backtest_params["sl_points"] = int(self.bt_widgets["bt_sl"].get())
            self.backtest_params["tp_points"] = int(self.bt_widgets["bt_tp"].get())
            self.backtest_params["min_confidence"] = float(self.bt_widgets["bt_confidence"].get())
            self.backtest_params["commission"] = float(self.bt_widgets["bt_commission"].get())
            self.backtest_params["spread"] = float(self.bt_widgets["bt_spread"].get())
            self.backtest_params["max_positions"] = int(self.bt_widgets["bt_max_pos"].get())
        except:
            self.log("❌ Неверные настройки!")
            self.play_error_sound()
            return
        
        self.btn_backtest.configure(state="disabled")
        self.backtest_results.configure(state="normal")
        self.backtest_results.delete("1.0", "end")
        self.backtest_results.insert("end", f"📋 НАСТРОЙКИ ТЕСТА:\n  Таймфрейм: {self.backtest_params['tf']}\n  Символ: {self.backtest_params['symbol']}\n  Период: {self.backtest_params['days']} дней\n  Баланс: ${self.backtest_params['initial_balance']}\n  Лот: {self.backtest_params['lot']}\n  SL/TP: {self.backtest_params['sl_points']}/{self.backtest_params['tp_points']} п.\n  {'─' * 50}\n\n")
        self.backtest_results.configure(state="disabled")
        threading.Thread(target=self.backtest_worker, daemon=True).start()
        
    def backtest_worker(self):
        try:
            symbol = self.backtest_params["symbol"]
            days = self.backtest_params["days"]
            initial_balance = self.backtest_params["initial_balance"]
            lot_size = self.backtest_params["lot"]
            sl_points = self.backtest_params["sl_points"]
            tp_points = self.backtest_params["tp_points"]
            min_confidence = self.backtest_params["min_confidence"]
            commission = self.backtest_params["commission"]
            spread = self.backtest_params["spread"]
            tf = self.tf_map.get(self.backtest_params["tf"], mt5.TIMEFRAME_M15)
            
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            rates = mt5.copy_rates_range(symbol, tf, start_date, end_date)
            
            if rates is None or len(rates) == 0:
                self.log("❌ Нет данных!"); self.play_error_sound()
                self.btn_backtest.configure(state="normal"); return
            
            df = pd.DataFrame(rates); df['time'] = pd.to_datetime(df['time'], unit='s')
            self.backtest_results.configure(state="normal")
            self.backtest_results.insert("end", f"📊 Баров: {len(df)} | Таймфрейм: {self.backtest_params['tf']}\n\n")
            self.backtest_results.configure(state="disabled")
            
            balance = initial_balance; equity = balance; trades = []; in_position = False
            peak_equity = initial_balance; max_drawdown = 0.0; max_drawdown_percent = 0.0
            total_commission = 0.0; total_spread_cost = 0.0
            
            for i in range(100, len(df)):
                if not self.is_trained: break
                hist_df = df.iloc[:i].copy()
                hist_df = self.calculate_indicators(hist_df); hist_df.dropna(inplace=True)
                if len(hist_df) < 50: continue
                
                if not hasattr(self, 'feature_columns'):
                    self.feature_columns = ['ret', 'ma_f', 'ma_s', 'rsi', 'macd']
                last = hist_df[self.feature_columns].iloc[-1].values.reshape(1, -1)
                last_scaled = self.scaler.transform(last)
                pred = self.nn_model.predict(last_scaled)[0]
                proba = self.nn_model.predict_proba(last_scaled)[0]
                confidence = max(proba) * 100
                price = hist_df.iloc[-1]['close']; time = hist_df.iloc[-1]['time']
                
                if not in_position and confidence >= min_confidence:
                    in_position = True; pos_type = "BUY" if pred == 1 else "SELL"
                    point = 0.0001 if symbol != "XAUUSD" else 0.01
                    spread_cost = spread * point * 100000 * lot_size; total_spread_cost += spread_cost
                    sl = price - sl_points * point if pos_type == "BUY" else price + sl_points * point
                    tp = price + tp_points * point if pos_type == "BUY" else price - tp_points * point
                    trades.append({'time': time, 'type': pos_type, 'entry': price, 'sl': sl, 'tp': tp, 'exit': None, 'profit': 0, 'exit_reason': None, 'spread': spread_cost})
                elif in_position:
                    last_trade = trades[-1]; current_price = price
                    if last_trade['type'] == "BUY":
                        if current_price <= last_trade['sl']:
                            profit = (last_trade['sl'] - last_trade['entry']) * 100000 * lot_size - commission
                            last_trade.update({'exit': current_price, 'profit': profit, 'exit_reason': "SL"}); equity += profit; total_commission += commission; in_position = False
                        elif current_price >= last_trade['tp']:
                            profit = (last_trade['tp'] - last_trade['entry']) * 100000 * lot_size - commission
                            last_trade.update({'exit': current_price, 'profit': profit, 'exit_reason': "TP"}); equity += profit; total_commission += commission; in_position = False
                    else:
                        if current_price >= last_trade['sl']:
                            profit = (last_trade['entry'] - last_trade['sl']) * 100000 * lot_size - commission
                            last_trade.update({'exit': current_price, 'profit': profit, 'exit_reason': "SL"}); equity += profit; total_commission += commission; in_position = False
                        elif current_price <= last_trade['tp']:
                            profit = (last_trade['entry'] - last_trade['tp']) * 100000 * lot_size - commission
                            last_trade.update({'exit': current_price, 'profit': profit, 'exit_reason': "TP"}); equity += profit; total_commission += commission; in_position = False
                    
                    if equity > peak_equity: peak_equity = equity
                    drawdown = peak_equity - equity
                    drawdown_percent = (drawdown / peak_equity) * 100 if peak_equity > 0 else 0
                    if drawdown > max_drawdown: max_drawdown, max_drawdown_percent = drawdown, drawdown_percent
            
            closed = [t for t in trades if t['exit'] is not None]
            if len(closed) == 0:
                self.backtest_results.configure(state="normal"); self.backtest_results.insert("end", "Сделок не совершено\n"); self.backtest_results.configure(state="disabled")
                self.btn_backtest.configure(state="normal"); return
            
            total_profit = sum(t['profit'] for t in closed)
            wins = len([t for t in closed if t['profit'] > 0]); losses = len([t for t in closed if t['profit'] < 0])
            win_rate = wins / len(closed) * 100; avg_profit = total_profit / len(closed)
            avg_drawdown = sum(t['profit'] for t in closed if t['profit'] < 0) / max(1, losses)
            final_balance = initial_balance + total_profit
            total_return = ((final_balance / initial_balance) - 1) * 100
            recovery_factor = total_profit / max_drawdown if max_drawdown > 0 else 0
            gross_profit = sum(t['profit'] for t in closed if t['profit'] > 0)
            gross_loss = abs(sum(t['profit'] for t in closed if t['profit'] < 0))
            profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
            
            self.backtest_results.configure(state="normal")
            self.backtest_results.insert("end", f"{'=' * 50}\n📊 РЕЗУЛЬТАТЫ БЭКЕСТИНГА\n{'=' * 50}\n\n")
            self.backtest_results.insert("end", f"💰 ФИНАНСОВЫЕ ПОКАЗАТЕЛИ:\n  Начальный баланс: ${initial_balance:.2f}\n  Финальный баланс: ${final_balance:.2f}\n  Общая прибыль: ${total_profit:.2f}\n  Комиссии: ${total_commission:.2f}\n  Спред: ${total_spread_cost:.2f}\n  Доходность: {total_return:.2f}%\n\n")
            self.backtest_results.insert("end", f"📈 СТАТИСТИКА СДЕЛОК:\n  Всего сделок: {len(closed)}\n  Прибыльных: {wins}\n  Убыточных: {losses}\n  Win Rate: {win_rate:.1f}%\n  Средняя сделка: ${avg_profit:.2f}\n\n")
            self.backtest_results.insert("end", f"📉 РИСКИ И ПРОСАДКА:\n  Макс. просадка: ${max_drawdown:.2f} ({max_drawdown_percent:.2f}%)\n  Сред. убыток: ${avg_drawdown:.2f}\n  Профит Фактор: {profit_factor:.2f}\n  Коэф. восстановления: {recovery_factor:.2f}\n\n")
            self.backtest_results.insert("end", f"{'=' * 50}\n📋 ОЦЕНКА СТРАТЕГИИ:\n")
            score = sum([win_rate >= 60, profit_factor >= 1.5, max_drawdown_percent <= 10, recovery_factor >= 2, total_return >= 20])
            rating = "🟢 ОТЛИЧНО" if score >= 4 else ("🟡 ХОРОШО" if score >= 3 else ("🟠 НОРМАЛЬНО" if score >= 2 else "🔴 ПЛОХО"))
            self.backtest_results.insert("end", f"  Рейтинг: {rating} ({score}/5)\n{'=' * 50}\n")
            self.backtest_results.see("end"); self.backtest_results.configure(state="disabled")
            
            if total_profit > 0:
                self.play_profit_sound()
                self.log(f"🎉 Бэкестинг завершён! Прибыль: ${total_profit:.2f} | Просадка: {max_drawdown_percent:.2f}%")
            else:
                self.log(f"⚠️ Бэкестинг завершён! Результат: ${total_profit:.2f}")
        except Exception as e:
            self.log(f"❌ Ошибка: {e}"); self.play_error_sound()
        finally:
            self.btn_backtest.configure(state="normal")
        
    def auto_loop(self):
        while self.is_trading:
            try:
                for symbol in self.symbols:
                    if not self.is_trading: break
                    action, confidence = self.get_ai_signal(symbol)
                    positions = mt5.positions_get(symbol=symbol); pos_count = len(positions) if positions else 0
                    self.update_trend_ui(symbol, action, confidence)
                    if pos_count < self.params["max_positions"] and action != "WAIT" and confidence >= self.params["min_confidence"]:
                        self.open_trade(symbol, action, confidence)
                    time.sleep(2)
                self.update_stats(); time.sleep(5)
            except Exception as e:
                self.log(f"❌ Ошибка: {e}"); self.play_error_sound(); time.sleep(5)
                
    def get_ai_signal(self, symbol):
        try:
            tf = self.tf_map.get(self.params["timeframe"], mt5.TIMEFRAME_M15)
            rates = mt5.copy_rates_from_pos(symbol, tf, 0, 100)
            if rates is None: return "WAIT", 0.0
            df = pd.DataFrame(rates); df = self.calculate_indicators(df); df.dropna(inplace=True)
            if len(df) < 50: return "WAIT", 0.0
            if not hasattr(self, 'feature_columns'): self.feature_columns = ['ret', 'ma_f', 'ma_s', 'rsi', 'macd']
            last = df[self.feature_columns].iloc[-1].values.reshape(1, -1)
            last_scaled = self.scaler.transform(last)
            pred = self.nn_model.predict(last_scaled)[0]
            proba = self.nn_model.predict_proba(last_scaled)[0]
            confidence = max(proba) * 100
            return ("BUY" if pred == 1 else "SELL"), confidence
        except Exception as e:
            self.log(f"❌ Ошибка сигнала: {e}"); return "WAIT", 0.0
            
    def open_trade(self, symbol, action, confidence):
        try:
            tick = mt5.symbol_info_tick(symbol)
            if not tick: return
            info = mt5.symbol_info(symbol)
            price = tick.ask if action == "BUY" else tick.bid
            sl = price - self.params["sl_points"] * info.point if action == "BUY" else price + self.params["sl_points"] * info.point
            tp = price + self.params["tp_points"] * info.point if action == "BUY" else price - self.params["tp_points"] * info.point
            request = {"action": mt5.TRADE_ACTION_DEAL, "symbol": symbol, "volume": self.params["lot"],
                      "type": mt5.ORDER_TYPE_BUY if action == "BUY" else mt5.ORDER_TYPE_SELL,
                      "price": price, "sl": sl, "tp": tp, "deviation": 10, "magic": 777777,
                      "comment": f"AI_{confidence:.0f}%", "type_time": mt5.ORDER_TIME_GTC, "type_filling": mt5.ORDER_FILLING_FOK}
            result = mt5.order_send(request)
            if result.retcode == mt5.TRADE_RETCODE_DONE:
                self.stats["trades"] += 1; self.log(f"✅ {action} {symbol} @ {price:.5f}"); self.play_trade_sound()
            else:
                self.log(f"❌ Ошибка ордера: {result.comment}"); self.play_error_sound()
        except Exception as e:
            self.log(f"❌ Ошибка: {e}"); self.play_error_sound()
            
    def update_trend_ui(self, symbol, action, confidence):
        if symbol in self.trend_rows:
            for tf in self.timeframes:
                self.trend_rows[symbol][tf].configure(text=action, text_color="#10b981" if action == "BUY" else ("#ef4444" if action == "SELL" else "#64748b"))
            self.trend_rows[symbol]["signal"].configure(text=f"{action} {confidence:.0f}%", text_color="#10b981" if action == "BUY" else ("#ef4444" if action == "SELL" else "#fbbf24"))
            
    def update_stats(self):
        try:
            acc_info = mt5.account_info()
            if acc_info:
                self.stats_labels["balance"].configure(text=f"Баланс: ${acc_info.balance:.2f}")
                self.stats_labels["equity"].configure(text=f"Эквити: ${acc_info.equity:.2f}")
                today = datetime.now().replace(hour=0, minute=0, second=0)
                history = mt5.history_deals_get(today, datetime.now())
                if history:
                    profit = sum(deal.profit for deal in history if deal.profit != 0)
                    wins = sum(1 for deal in history if deal.profit > 0)
                    total = len([d for d in history if d.profit != 0])
                    self.stats_labels["profit"].configure(text=f"Прибыль за день: ${profit:.2f}", text_color="#10b981" if profit >= 0 else "#ef4444")
                    self.stats_labels["trades"].configure(text=f"Сделок: {total}")
                    wr = (wins / total * 100) if total > 0 else 0
                    self.stats_labels["winrate"].configure(text=f"Win Rate: {wr:.1f}%")
            self.update_monitoring()
        except:
            pass

if __name__ == "__main__":
    print("\n" + "="*70)
    print("⚡ AI СКАЛЬПЕР PRO")
    print("="*70)
    print("📋 ИСПОЛЬЗОВАНИЕ:")
    print("1. Откройте MetaTrader 5")
    print("2. Войдите в счёт")
    print("3. Нажмите ПОДКЛЮЧИТЬ MT5")
    print("4. Обучите ИИ и запустите торговлю")
    print("="*70 + "\n")
    
    app = TakePropipsPro()
    app.mainloop()