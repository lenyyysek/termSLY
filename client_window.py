import os
import math
from datetime import datetime, timedelta
from functools import partial

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QFont, QCursor
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QPushButton, QFrame, QGridLayout, QMessageBox, QScrollArea, QTableWidget,
    QTableWidgetItem
)


class Card(QFrame):
    def __init__(self, image_path, title, subtitle, height=180, parent=None):
        super().__init__(parent)
        self.setFixedHeight(height)
        self.setStyleSheet("QFrame { border-radius: 12px; background-color: #1a1a1a; }")

        bg = QLabel(self)
        if os.path.exists(image_path):
            pix = QPixmap(image_path)
            bg.setPixmap(pix.scaledToHeight(height, Qt.TransformationMode.SmoothTransformation))
            bg.setAlignment(Qt.AlignmentFlag.AlignCenter)
            bg.setStyleSheet("border-radius: 12px;")

        overlay = QWidget(self)
        overlay.setStyleSheet("background: rgba(0, 0, 0, 0.45); border-radius: 12px;")
        overlay.setGeometry(0, 0, 800, height)

        v = QVBoxLayout(overlay)
        v.setContentsMargins(14, 10, 14, 10)
        v.addStretch()

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("color: white; font-weight: bold;")
        title_lbl.setFont(QFont("Segoe UI", 10))

        sub_lbl = QLabel(subtitle)
        sub_lbl.setStyleSheet("color: #d0d0d0;")
        sub_lbl.setFont(QFont("Segoe UI", 8))

        v.addWidget(title_lbl)
        v.addWidget(sub_lbl)


class HeroCard(QFrame):
    def __init__(self, image_path, title, subtitle, height=260, parent=None):
        super().__init__(parent)
        self.setFixedHeight(height)
        self.setStyleSheet("QFrame { border-radius: 14px; background-color: #222; }")

        bg = QLabel(self)
        if os.path.exists(image_path):
            pix = QPixmap(image_path)
            bg.setPixmap(pix.scaledToHeight(height, Qt.TransformationMode.SmoothTransformation))
            bg.setAlignment(Qt.AlignmentFlag.AlignCenter)
            bg.setStyleSheet("border-radius: 14px;")

        overlay = QWidget(self)
        overlay.setStyleSheet("background: rgba(0, 0, 0, 0.55); border-radius: 14px;")
        overlay.setGeometry(0, 0, 800, height)

        v = QVBoxLayout(overlay)
        v.setContentsMargins(24, 18, 24, 18)

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("color: white; font-weight: bold;")
        title_lbl.setFont(QFont("Segoe UI", 16))

        sub_lbl = QLabel(subtitle)
        sub_lbl.setStyleSheet("color: #cfcfcf;")
        sub_lbl.setFont(QFont("Segoe UI", 9))

        v.addStretch()
        v.addWidget(title_lbl)
        v.addWidget(sub_lbl)
        v.addSpacing(8)


class ClientWindow(QMainWindow):
    def __init__(self, conn=None, client_id=None):
        super().__init__()
        self.conn = conn
        self.client_id = client_id
        self.start_hour = 9
        self.end_hour = 19
        self.hours = list(range(self.start_hour, self.end_hour))
        self.services = {}
        self.week_schedule = []
        self.employees = []

        self.setWindowTitle("Термы SLY - Клиент")
        self.setFixedSize(960, 600)
        self.setStyleSheet("background-color: #0f0f0f; color: white;")

        img_dir = os.path.join(os.path.dirname(__file__), "images")

        self.hero_img = os.path.join(img_dir, "massage.png")
        self.pool_img = os.path.join(img_dir, "bassein.png")
        self.sauna_img = os.path.join(img_dir, "sauna.png")
        self.profile_img = os.path.join(img_dir, "profile.png")

        self.service_images = {
            "Бассейн": "bassein.png",
            "Массаж": "massage.png",
            "Сауна": "sauna.png",
            "Уходовые процедуры": "uhod.png"
        }

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(18)

        # Sidebar
        sidebar = QFrame()
        sidebar.setFixedWidth(180)
        sidebar.setStyleSheet("QFrame { background-color: #141414; border-radius: 16px; }")

        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(16, 20, 16, 20)
        sb_layout.setSpacing(14)

        title = QLabel("Меню")
        title.setStyleSheet("color: white; font-size: 14px; font-weight: 600;")
        sb_layout.addWidget(title)
        sb_layout.addSpacing(6)

        def menu_button(text, func=None):
            btn = QPushButton(f"{text}")
            btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            btn.setFixedHeight(46)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #1a1a1a;
                    color: #d0d0d0;
                    border: 1px solid #202020;
                    border-radius: 12px;
                    text-align: left;
                    padding-left: 14px;
                    font-size: 13px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background-color: #2a2a2a;
                    color: white;
                }
            """)
            if func:
                btn.clicked.connect(func)
            return btn

        self.btn_home = menu_button("Главная", self.show_home)
        self.btn_services = menu_button("Услуги", self.show_services)
        self.btn_schedule = menu_button( "Расписание", self.show_schedule)
        self.btn_contacts = menu_button("Контакты", self.show_contacts)
        self.btn_profile = menu_button("Профиль", self.show_profile)

        for btn in [self.btn_home, self.btn_services, self.btn_schedule, self.btn_contacts, self.btn_profile]:
            sb_layout.addWidget(btn)

        sb_layout.addStretch()
        main_layout.addWidget(sidebar)

        # Content area
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(10, 0, 10, 0)
        self.content_layout.setSpacing(14)
        main_layout.addWidget(self.content_widget, stretch=1)

        self._init_home_tab()
        self._init_services_tab()
        self._init_schedule_tab()
        self._init_contacts_tab()
        self._init_profile_tab()

        self.show_home()

    def _clear_content(self):
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            w = item.widget()
            if w:
                w.setParent(None)

    def _init_home_tab(self):
        self.home_widget = QWidget()
        layout = QVBoxLayout(self.home_widget)
        layout.setSpacing(14)
        layout.setContentsMargins(0, 0, 0, 0)

        lbl_page = QLabel("Главная")
        lbl_page.setFont(QFont("Segoe UI", 10))
        lbl_page.setStyleSheet("color: #cfcfcf;")
        layout.addWidget(lbl_page)

        hero_card = HeroCard(self.hero_img,
                            "Откройте для себя термы SLY",
                            "Наслаждайтесь релаксацией и заботой о здоровье в наших термах")
        layout.addWidget(hero_card)

        row = QHBoxLayout()
        row.setSpacing(14)

        card_services = Card(self.pool_img, "Услуги", "Широкий выбор процедур для вашего комфорта")
        card_services.mousePressEvent = lambda e: self.show_services()

        card_schedule = Card(self.sauna_img, "Расписание", "Запись на процедуры в удобное время")
        card_schedule.mousePressEvent = lambda e: self.show_schedule()

        row.addWidget(card_services)
        row.addWidget(card_schedule)
        layout.addLayout(row)

        layout.addStretch()

    def _init_services_tab(self):
        self.services_widget = QWidget()
        layout = QVBoxLayout(self.services_widget)
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(20)

        lbl_title = QLabel("Услуги")
        lbl_title.setStyleSheet("font-size: 22px; font-weight: bold; color: white; margin-bottom: 10px;")
        layout.addWidget(lbl_title)

        img_dir = os.path.join(os.path.dirname(__file__), "images")

        def service_card(image, title, subtitle):
            card = QFrame()
            card.setFixedSize(350, 250)
            card.setStyleSheet("QFrame { background-color: #181818; border-radius: 16px; }")

            v = QVBoxLayout(card)
            v.setContentsMargins(0, 0, 0, 0)
            v.setSpacing(0)

            img = QLabel()
            img.setFixedHeight(180)
            img_path = os.path.join(img_dir, image)

            if os.path.exists(img_path):
                pix = QPixmap(img_path)
                img.setPixmap(pix.scaled(350, 180, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                        Qt.TransformationMode.SmoothTransformation))
                img.setStyleSheet("border-top-left-radius: 16px; border-top-right-radius: 16px;")

            v.addWidget(img)

            text_container = QWidget()
            t_layout = QVBoxLayout(text_container)
            t_layout.setContentsMargins(14, 10, 14, 10)
            t_layout.setSpacing(4)

            lbl1 = QLabel(title)
            lbl1.setStyleSheet("font-size: 15px; font-weight: bold; color: white;")

            lbl2 = QLabel(subtitle)
            lbl2.setStyleSheet("font-size: 13px; color: #c0c0c0;")

            t_layout.addWidget(lbl1)
            t_layout.addWidget(lbl2)
            v.addWidget(text_container)

            return card

        row1 = QHBoxLayout()
        row1.setSpacing(16)
        row1.addWidget(service_card("bassein.png", "Бассейн", "Оздоровление и расслабление"))
        row1.addWidget(service_card("massage.png", "Массаж", "Различные виды массажа"))
        layout.addLayout(row1)

        row2 = QHBoxLayout()
        row2.setSpacing(16)
        row2.addWidget(service_card("sauna.png", "Сауна", "Здоровье и стрессоустойчивость"))
        row2.addWidget(service_card("uhod.png", "Уходовые процедуры", "Для красоты и здоровья"))
        layout.addLayout(row2)

        layout.addStretch()

    def _init_schedule_tab(self):
        self.schedule_widget = QWidget()
        layout = QHBoxLayout(self.schedule_widget)
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(12)

        self.services = self._load_services()
        self.week_schedule = self._build_fixed_week_schedule()

        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(12)

        header_row = QHBoxLayout()
        title_lbl = QLabel("Расписание")
        title_lbl.setFont(QFont("Segoe UI", 20))
        title_lbl.setStyleSheet("color: white;")
        header_row.addWidget(title_lbl)
        header_row.addStretch()

        profile = QLabel()
        profile.setFixedSize(36, 36)
        profile.setStyleSheet("""
            QLabel {
                background-color: #2a2a2a;
                border-radius: 18px;
                color: #ddd;
                qproperty-alignment: AlignCenter;
            }
        """)
        profile.setText("U")
        header_row.addWidget(profile)

        right_layout.addLayout(header_row)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { background-color: transparent; border: none; }")

        self.schedule_frame = QFrame()
        self.schedule_frame.setStyleSheet("QFrame { background-color: transparent; }")
        self.schedule_layout = QVBoxLayout(self.schedule_frame)
        self.schedule_layout.setContentsMargins(0, 6, 0, 0)
        self.schedule_layout.setSpacing(6)

        scroll.setWidget(self.schedule_frame)
        right_layout.addWidget(scroll, stretch=1)
        layout.addLayout(right_layout)

        self._build_week_grid()

    def _load_services(self):
        services = {}
        if not self.conn:
            return services

        try:
            if not self.conn.is_connected():
                self.conn.reconnect()

            cur = self.conn.cursor(dictionary=True)
            cur.execute("""
                SELECT service_name, category, duration, price
                FROM services
                WHERE is_active = TRUE
            """)
            rows = cur.fetchall()
            cur.close()

            for r in rows:
                name = r['service_name']
                services[name] = {
                    'category': r.get('category'),
                    'duration': int(r.get('duration') or 60),
                    'price': float(r.get('price') or 0.0)
                }

        except Exception as e:
            QMessageBox.critical(self, "Ошибка загрузки данных",
                                f"Ошибка при загрузке услуг:\n{e}")

        return services

    def _build_fixed_week_schedule(self):
        s = self.services
        if not s:
            return []

        def choose(name_options):
            for n in name_options:
                if n in s:
                    return n
            return list(s.keys())[0]

        assignments = [
            (['Бассейн с гидромассажем', 'Бассейн'], 0, 9),
            (['Детский бассейн', 'Бассейн с гидромассажем'], 1, 9),
            (['Расслабляющий массаж', 'Лечебный массаж'], 2, 11),
            (['Русская баня на дровах', 'Финская сауна'], 3, 12),
            (['Бассейн с гидромассажем'], 4, 14),
            (['SPA-обертывание', 'Ароматерапия'], 5, 15),
            (['SPA-обертывание', 'Уходовые процедуры'], 6, 16),
            (['Спортивный массаж', 'Лечебный массаж'], 1, 13),
            (['Хаммам', 'Финская сауна'], 3, 9),
        ]

        schedule = []
        for opts, day, start in assignments:
            name = choose(opts)
            duration = s.get(name, {}).get('duration', 60)
            schedule.append({'name': name, 'day': day, 'start': start, 'duration': duration})

        return schedule

    def clear_schedule_layout(self):
        while self.schedule_layout.count():
            item = self.schedule_layout.takeAt(0)
            w = item.widget()
            if w:
                w.setParent(None)

    def _build_week_grid(self):
        self.clear_schedule_layout()

        header = QHBoxLayout()
        header.setSpacing(0)
        days = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']
        today = datetime.today()
        monday = today - timedelta(days=today.weekday())
        dates = [(monday + timedelta(days=i)).day for i in range(7)]

        left_spacer = QLabel("")
        left_spacer.setFixedWidth(70)
        header.addWidget(left_spacer)

        for i, d in enumerate(days):
            col = QLabel(f'{d}\n{dates[i]}')
            col.setStyleSheet("color: #cfcfcf; padding: 10px;")
            col.setAlignment(Qt.AlignmentFlag.AlignCenter)
            col.setFixedHeight(60)
            header.addWidget(col)

        self.schedule_layout.addLayout(header)

        grid_container = QFrame()
        grid_container.setStyleSheet("QFrame { background-color: #0f0f0f; }")
        grid_layout = QGridLayout(grid_container)
        grid_layout.setContentsMargins(0, 0, 0, 0)
        grid_layout.setSpacing(8)

        row_height = 60

        for r, hour in enumerate(self.hours):
            time_lbl = QLabel(f"{hour}:00")
            time_lbl.setFixedWidth(70)
            time_lbl.setFixedHeight(row_height)
            time_lbl.setStyleSheet("color: #9f9f9f; padding-left: 8px;")
            time_lbl.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
            grid_layout.addWidget(time_lbl, r, 0)

        for r in range(len(self.hours)):
            for c in range(7):
                cell = QFrame()
                cell.setFixedHeight(row_height)
                cell.setStyleSheet(
                    "QFrame { background-color: transparent; border-radius: 6px; border: 1px solid rgba(255,255,255,0.02); }")
                grid_layout.addWidget(cell, r, c + 1)

        for item in self.week_schedule:
            name = item["name"]
            day = item["day"]
            start_hour_item = item["start"]
            duration_min = item["duration"]

            start_row = start_hour_item - self.start_hour
            if start_row < 0 or start_row >= len(self.hours):
                continue

            span = max(1, math.ceil(duration_min / 60))
            if start_row + span > len(self.hours):
                span = len(self.hours) - start_row

            start_datetime = monday + timedelta(days=day, hours=start_hour_item)

            btn = QPushButton(name)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255,255,255,0.05);
                    color: white;
                    border-radius: 10px;
                    padding: 10px 8px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background-color: rgba(255,255,255,0.10);
                }
            """)
            btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            btn.clicked.connect(partial(self.open_booking, service_name=name, start_datetime=start_datetime))
            grid_layout.addWidget(btn, start_row, day + 1, span, 1)

        self.schedule_layout.addWidget(grid_container)

    def open_booking(self, service_name, start_datetime):
        if not self.client_id or not self.conn:
            QMessageBox.warning(self, "Ошибка", "Не удалось определить клиента или подключение к БД.")
            return

        try:
            from booking_window import BookingWindow
            self.booking_window = BookingWindow(
                conn=self.conn,
                client_id=self.client_id,
                service_name=service_name,
                start_datetime=start_datetime
            )
            self.booking_window.show()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть окно бронирования:\n{e}")

    def _init_contacts_tab(self):
        self.contacts_widget = QWidget()
        layout = QHBoxLayout(self.contacts_widget)
        layout.setContentsMargins(10, 50, 10, 0)
        layout.setSpacing(18)

        left_col = QVBoxLayout()
        left_col.setSpacing(12)

        lbl_title = QLabel("Контакты")
        lbl_title.setStyleSheet("color: white; font-weight: bold; font-size: 20px;")
        left_col.addWidget(lbl_title)

        lbl_addr = QLabel("Адрес\nг. Москва, Вертолетчиков 4к2")
        lbl_addr.setStyleSheet("color: #d0d0d0; font-size: 13px;")
        left_col.addWidget(lbl_addr)

        lbl_tel = QLabel("Телефон\n+7 (123) 456-78-90")
        lbl_tel.setStyleSheet("color: #d0d0d0; font-size: 13px;")
        left_col.addWidget(lbl_tel)

        lbl_email = QLabel("E-mail\ninfo@termysly.com")
        lbl_email.setStyleSheet("color: #d0d0d0; font-size: 13px;")
        left_col.addWidget(lbl_email)

        left_col.addStretch()
        layout.addLayout(left_col)

        map_label = QLabel()
        map_label.setFixedSize(450, 280)
        img_path = os.path.join(os.path.dirname(__file__), "images", "img.png")

        if os.path.exists(img_path):
            pix_map = QPixmap(img_path)
            map_label.setPixmap(pix_map.scaled(450, 280, Qt.AspectRatioMode.KeepAspectRatio,
                                              Qt.TransformationMode.SmoothTransformation))
            map_label.setScaledContents(True)
        else:
            map_label.setStyleSheet("""
                QLabel {
                    background-color: #2a2a2a;
                    border-radius: 12px;
                    color: #9f9f9f;
                    qproperty-alignment: AlignCenter;
                    font-size: 32px;
                }
            """)
            map_label.setText("🗺️")

        layout.addWidget(map_label, alignment=Qt.AlignmentFlag.AlignTop)

    def _init_profile_tab(self):
        self.profile_widget = QWidget()
        layout = QVBoxLayout(self.profile_widget)
        layout.setContentsMargins(20, 10, 20, 10)
        layout.setSpacing(15)

        lbl_title = QLabel("Профиль пользователя")
        lbl_title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        lbl_title.setStyleSheet("color: white;")
        layout.addWidget(lbl_title)

        self.profile_info = QLabel()
        self.profile_info.setStyleSheet("font-size: 12pt; color: #dddddd;")
        layout.addWidget(self.profile_info)

        visits_label = QLabel("История визитов")
        visits_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        visits_label.setStyleSheet("color: white; margin-top: 10px;")
        layout.addWidget(visits_label)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Дата и время", "Услуга", "Статус"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #1a1a1a;
                color: white;
                gridline-color: #333;
                border-radius: 8px;
            }
            QHeaderView::section {
                background-color: #222;
                color: #ddd;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.table)

        self._load_profile_data()

        self.logout_btn = QPushButton("Выйти из аккаунта")
        self.logout_btn.setFixedHeight(30)
        self.logout_btn.setMinimumWidth(180)
        self.logout_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #800000;
                color: white;
                border-radius: 10px;
                font-weight: bold;
                font-size: 13px;
                padding: 8px 16px;
                margin-top: 0px;
            }
            QPushButton:hover {
                background-color: #a00000;
            }
        """)

        btn_layout = QHBoxLayout()
        btn_layout.setContentsMargins(0, 0, 0, 0)
        btn_layout.addWidget(self.logout_btn, alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addLayout(btn_layout)

        self.logout_btn.clicked.connect(self._on_logout_clicked)

    def _get_client_data(self):
        try:
            cur = self.conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM clients WHERE client_id = %s", (self.client_id,))
            data = cur.fetchone()
            cur.close()
            return data
        except Exception as e:
            print("Ошибка получения клиента:", e)
            return None

    def _load_visits(self):
        try:
            cur = self.conn.cursor(dictionary=True)
            cur.execute("""
                SELECT b.start_datetime, s.service_name, b.status
                FROM bookings b
                LEFT JOIN services s ON b.service_id = s.service_id
                WHERE b.client_id = %s
                ORDER BY b.start_datetime DESC
            """, (self.client_id,))
            visits = cur.fetchall()
            cur.close()

            self.table.setRowCount(len(visits))

            for i, v in enumerate(visits):
                self.table.setItem(i, 0, QTableWidgetItem(self._fmt_date(v["start_datetime"])))
                self.table.setItem(i, 1, QTableWidgetItem(v["service_name"] or "—"))
                self.table.setItem(i, 2, QTableWidgetItem(v["status"]))

        except Exception as e:
            print("Ошибка загрузки визитов:", e)

    def _fmt_date(self, dt):
        if not dt:
            return ""

        if isinstance(dt, datetime):
            return dt.strftime("%d.%m.%Y %H:%M")

        try:
            return datetime.fromisoformat(str(dt)).strftime("%d.%m.%Y %H:%M")
        except Exception:
            return str(dt)

    def _load_profile_data(self):
        client = self._get_client_data()
        if client:
            info_text = (
                f"<b>ФИО:</b> {client['last_name']} {client['first_name']} {client['middle_name']}<br>"
                f"<b>Телефон:</b> {client['phone']}<br>"
                f"<b>Email:</b> {client['email']}<br>"
                f"<b>Дата регистрации:</b> {self._fmt_date(client['registration_date'])}"
            )
            self.profile_info.setText(info_text)
            self._load_visits()
        else:
            self.profile_info.setText("Ошибка: данные клиента не найдены.")
            self.table.setRowCount(0)

    def _on_logout_clicked(self):
        self.close()
        from entering_window import LoginWindow
        self.entering_window = LoginWindow()
        self.entering_window.show()

    def show_home(self):
        self._clear_content()
        self.content_layout.addWidget(self.home_widget)

    def show_services(self):
        self._clear_content()
        self.content_layout.addWidget(self.services_widget)

    def show_schedule(self):
        self._clear_content()
        self.content_layout.addWidget(self.schedule_widget)

    def show_contacts(self):
        self._clear_content()
        self.content_layout.addWidget(self.contacts_widget)

    def show_profile(self):
        self._clear_content()
        self._load_profile_data()
        self.content_layout.addWidget(self.profile_widget)