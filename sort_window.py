from PyQt6 import QtCore, QtGui, QtWidgets
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QFrame,
    QLabel, QStackedWidget, QTableWidget, QTableWidgetItem, QMessageBox,
    QHeaderView, QAbstractItemView, QLineEdit, QComboBox, QDialog,
    QFormLayout, QDialogButtonBox, QGridLayout, QScrollArea
)

import mysql.connector
import os


class EditDialog(QDialog):
    def __init__(self, table_name, headers, headers_display, data=None, conn=None, parent=None):
        super().__init__()
        self.table_name = table_name
        self.headers = headers
        self.headers_display = headers_display
        self.data = data
        self.conn = conn

        self.setWindowTitle("Редактирование записи" if data else "Добавление записи")
        self.setMinimumWidth(350)

        layout = QVBoxLayout(self)
        form_layout = QFormLayout()
        self.edits = {}

        start_index = 1 if data else 0
        for i in range(start_index, len(headers)):
            label = headers_display[i]
            key = headers[i]
            le = QLineEdit()
            if data:
                val = data.get(key)
                if val is None:
                    val = ""
                le.setText(str(val))
            self.edits[key] = le
            form_layout.addRow(label, le)

        layout.addLayout(form_layout)

        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btn_box.accepted.connect(self.accept)
        btn_box.rejected.connect(self.reject)
        layout.addWidget(btn_box)

    def get_data(self):
        return {k: v.text() for k, v in self.edits.items()}


class DBTableWidget(QWidget):
    def __init__(self, conn, table_name, headers, headers_display, parent=None):
        super().__init__()
        self.conn = conn
        self.table_name = table_name
        self.headers = headers
        self.headers_display = headers_display
        self._hovered_row = -1

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(30, 30, 30, 30)
        self.layout.setSpacing(20)

        # Button panel
        btn_panel = QHBoxLayout()
        btn_panel.setSpacing(12)

        self.btn_add = QPushButton("Добавить")
        self.btn_refresh = QPushButton("Обновить")

        for btn in (self.btn_add, self.btn_refresh):
            btn.setCursor(QtGui.QCursor(Qt.CursorShape.PointingHandCursor))
            btn.setFixedHeight(36)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #1f1f1f;
                    color: #f0f0f0;
                    border: 1px solid rgba(255, 255, 255, 0.05);
                    border-radius: 10px;
                    padding: 6px 18px;
                    font-size: 11pt;
                    font-family: 'Segoe UI';
                }
                QPushButton:hover {
                    background-color: #2a2a2a;
                    border: 1px solid rgba(255, 255, 255, 0.1);
                }
                QPushButton:pressed {
                    background-color: #111;
                }
            """)

        btn_panel.addWidget(self.btn_add)
        btn_panel.addWidget(self.btn_refresh)
        btn_panel.addStretch()
        self.layout.addLayout(btn_panel)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(len(headers) + 1)
        self.table.setHorizontalHeaderLabels(headers_display + ["Действия"])
        self.table.horizontalHeader().setStretchLastSection(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setMouseTracking(True)

        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #121212;
                color: #f0f0f0;
                gridline-color: rgba(255,255,255,0.05);
                border: 1px solid rgba(255,255,255,0.07);
                border-radius: 14px;
                font-size: 10.5pt;
                font-family: 'Segoe UI';
                selection-background-color: rgba(255,255,255,0.05);
            }
            QHeaderView::section {
                background-color: #181818;
                color: #cccccc;
                font-weight: bold;
                font-size: 10.5pt;
                border: none;
                padding: 8px;
                border-bottom: 1px solid rgba(255,255,255,0.08);
            }
            QTableWidget::item {
                padding: 6px;
                border: none;
            }
            QTableWidget::item:selected {
                background-color: rgba(255,255,255,0.08);
                color: #ffffff;
            }
            QScrollBar:vertical {
                background: #121212;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #2a2a2a;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical:hover {
                background: #3a3a3a;
            }
        """)

        self.layout.addWidget(self.table)

        shadow = QtWidgets.QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setXOffset(0)
        shadow.setYOffset(3)
        shadow.setColor(QtGui.QColor(0, 0, 0, 160))
        self.table.setGraphicsEffect(shadow)

        self.table.cellEntered.connect(self.on_cell_hover)

        self.btn_refresh.clicked.connect(self.load_data)
        self.btn_add.clicked.connect(self.add_row)

        self.load_data()

    def load_data(self):
        try:
            if not self.conn.is_connected():
                self.conn.reconnect()

            cur = self.conn.cursor(dictionary=True)
            cur.execute(f"SELECT * FROM {self.table_name}")
            rows = cur.fetchall()
            cur.close()

            self.table.setRowCount(len(rows))

            for r, row in enumerate(rows):
                for c, key in enumerate(self.headers):
                    val = row.get(key)
                    if val is None:
                        val = ""
                    item = QTableWidgetItem(str(val))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.table.setItem(r, c, item)

                self._create_action_buttons(r, rows[r])

            self.table.resizeColumnsToContents()
            self.table.resizeRowsToContents()
            self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка загрузки данных",
                                f"Не удалось загрузить данные из таблицы {self.table_name}: \n{e}")

    def _create_action_buttons(self, row, row_data):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        btn_edit = QPushButton("✎")
        btn_edit.setToolTip("Редактировать")
        btn_edit.setCursor(QtGui.QCursor(Qt.CursorShape.PointingHandCursor))
        btn_edit.setFixedSize(28, 28)
        btn_edit.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.03);
                color: #b0b0b0;
                border: none;
                border-radius: 6px;
                font-size: 13pt;
            }
            QPushButton:hover {
                background-color: rgba(102, 204, 255, 0.15);
                color: #66cccc;
            }
        """)
        btn_edit.clicked.connect(lambda: self.edit_row(row_data))

        btn_delete = QPushButton("✕")
        btn_delete.setToolTip("Удалить")
        btn_delete.setCursor(QtGui.QCursor(Qt.CursorShape.PointingHandCursor))
        btn_delete.setFixedSize(28, 28)
        btn_delete.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.03);
                color: #b0b0b0;
                border: none;
                border-radius: 6px;
                font-size: 13pt;
            }
            QPushButton:hover {
                background-color: rgba(255, 102, 102, 0.15);
                color: #ff6666;
            }
        """)
        btn_delete.clicked.connect(lambda: self.delete_row(row_data))

        layout.addWidget(btn_edit)
        layout.addWidget(btn_delete)
        layout.addStretch()

        self.table.setCellWidget(row, len(self.headers), widget)

    def on_cell_hover(self, row, column):
        if row != self._hovered_row:
            self._hovered_row = -1
            self._set_action_buttons_visible(self._hovered_row, False)
            self._set_action_buttons_visible(row, True)
            self._hovered_row = row

    def _set_action_buttons_visible(self, row, visible):
        widget = self.table.cellWidget(row, len(self.headers))
        if widget:
            widget.setVisible(visible)

    def add_row(self):
        dlg = EditDialog(self.table_name, self.headers, self.headers_display, data=None, conn=self.conn, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            new_data = dlg.get_data()
            try:
                if not self.conn.is_connected():
                    self.conn.reconnect()

                cur = self.conn.cursor()
                keys = ", ".join(new_data.keys())
                placeholders = ", ".join(["%s"] * len(new_data))
                values = tuple(new_data.values())
                sql = f"INSERT INTO {self.table_name} ({keys}) VALUES ({placeholders})"
                cur.execute(sql, values)
                self.conn.commit()
                cur.close()
                self.load_data()

            except mysql.connector.Error as e:
                QMessageBox.critical(self, "Ошибка добавления", f"Не удалось добавить запись:\n{e.msg}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка добавления", f"Не удалось добавить запись:\n{e}")

    def edit_row(self, row_data):
        dlg = EditDialog(self.table_name, self.headers, self.headers_display, data=row_data, conn=self.conn, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            updated_data = dlg.get_data()
            try:
                if not self.conn.is_connected():
                    self.conn.reconnect()

                cur = self.conn.cursor()
                pk_key = self.headers[0]
                pk_value = row_data.get(pk_key)
                set_clause = ", ".join(f"{k}=%s" for k in updated_data.keys())
                values = tuple(updated_data.values()) + (pk_value,)
                sql = f"UPDATE {self.table_name} SET {set_clause} WHERE {pk_key}=%s"
                cur.execute(sql, values)
                self.conn.commit()
                cur.close()
                self.load_data()

            except mysql.connector.Error as e:
                QMessageBox.critical(self, "Ошибка обновления", f"Не удалось обновить запись:\n{e.msg}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка обновления", f"Не удалось обновить запись:\n{e}")

    def delete_row(self, row_data):
        res = QMessageBox.question(self, "Удалить запись",
                                   "Вы действительно хотите удалить эту запись?",
                                   QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if res == QMessageBox.StandardButton.Yes:
            try:
                if not self.conn.is_connected():
                    self.conn.reconnect()

                cur = self.conn.cursor()
                pk_key = self.headers[0]
                pk_value = row_data.get(pk_key)
                cur.execute(f"DELETE FROM {self.table_name} WHERE {pk_key}=%s", (pk_value,))
                self.conn.commit()
                cur.close()
                self.load_data()

            except mysql.connector.Error as e:
                QMessageBox.critical(self, "Ошибка удаления", f"Не удалось удалить запись: \n{e.msg}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка удаления", f"Не удалось удалить запись: \n{e}")


class EmployeesWindow(QMainWindow):
    def __init__(self, conn):
        super().__init__()
        self.conn = conn
        self.current_table = None

        self.setWindowTitle("Термы SLY - Панель администратора")
        self.resize(960, 600)
        self.setStyleSheet("background-color: #0f0f0f; color: #f5f5f5;")

        # Center window
        screen = QtWidgets.QApplication.primaryScreen()
        if screen:
            screen_geometry = screen.availableGeometry()
            x = (screen_geometry.width() - self.width()) // 2
            y = (screen_geometry.height() - self.height()) // 2
            self.move(x, y)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setFixedWidth(220)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #141414;
                border-right: 1px solid rgba(255, 255, 255, 0.05);
            }
            QPushButton {
                background-color: transparent;
                color: #d0d0d0;
                font-size: 11.5pt;
                text-align: left;
                padding: 10px 20px;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: rgba(255,255,255,0.05);
                color: white;
            }
            QPushButton:checked {
                background-color: rgba(255,255,255,0.1);
                color: white;
            }
        """)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(20, 30, 20, 30)
        sidebar_layout.setSpacing(15)

        title = QLabel("Термы SLY")
        title_font = QtGui.QFont("Segoe UI", 16, QtGui.QFont.Weight.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: white;")
        sidebar_layout.addWidget(title)
        sidebar_layout.addSpacing(20)

        self.menu_buttons = {}

        tables = [
            ("main", "Главная", []),
            ("employees", "Сотрудники", [
                "employee_id", "last_name", "first_name", "middle_name",
                "position_id", "phone", "email", "hire_date", "password_hash"
            ]),
            ("positions", "Должности", ["position_id", "position_name", "daily_rate"]),
            ("services", "Услуги", ["service_id", "service_name", "category", "duration", "price", "is_active"]),
            ("clients", "Клиенты", [
                "client_id", "last_name", "first_name", "middle_name",
                "phone", "email", "registration_date", "password_hash"
            ]),
        ]

        headers_map = {
            "employees": [
                "employee_id", "last_name", "first_name", "middle_name",
                "position_id", "phone", "email", "hire_date", "password_hash"
            ],
            "positions": ["position_id", "position_name", "daily_rate"],
            "services": ["service_id", "service_name", "category", "duration", "price", "is_active"],
            "clients": [
                "client_id", "last_name", "first_name", "middle_name",
                "phone", "email", "registration_date", "password_hash"
            ],
            "bookings": ["booking_id", "client_id", "service_id", "employee_id", "start_datetime", "status", "is_paid", "amount"],
            "payments": ["payment_id", "booking_id", "payment_date", "amount", "method", "status"]
        }

        headers_display_map = {
            "employees": [
                "ID", "Фамилия", "Имя", "Отчество",
                "ID должности", "Телефон", "Email", "Дата приема", "Пароль"
            ],
            "positions": ["ID", "Должность", "Дневная ставка"],
            "services": ["ID", "Название услуги", "Категория", "Длительность", "Цена", "Активна"],
            "clients": [
                "ID", "Фамилия", "Имя", "Отчество",
                "Телефон", "Email", "Дата регистрации", "Пароль"
            ],
            "bookings": ["ID", "ID клиента", "ID услуги", "ID сотрудника", "Дата и время", "Статус", "Оплачен", "Сумма"],
            "payments": ["ID", "ID брони", "Дата оплаты", "Сумма", "Метод", "Статус"]
        }

        for table, display_name, cols in tables:
            btn = QPushButton(f"{display_name}")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, t=table: self.switch_tab(t))
            sidebar_layout.addWidget(btn)
            self.menu_buttons[table] = btn

        sidebar_layout.addStretch()
        main_layout.addWidget(sidebar)

        # Stacked widget for content
        self.stack = QStackedWidget()
        main_layout.addWidget(self.stack, 1)

        # Home widget
        home_widget = QWidget()
        home_layout = QVBoxLayout(home_widget)
        home_layout.setContentsMargins(40, 40, 40, 40)
        home_layout.setSpacing(30)

        title_main = QLabel("Главная")
        title_main.setFont(QtGui.QFont("Segoe UI", 18, QtGui.QFont.Weight.Bold))
        title_main.setStyleSheet("color: white;")
        home_layout.addWidget(title_main)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                background-color: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background: #141414;
                width: 10px;
                margin: 0px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #2a2a2a;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical:hover {
                background: #3a3a3a;
            }
        """)

        scroll_content = QWidget()
        scroll_layout = QGridLayout(scroll_content)
        scroll_layout.setSpacing(20)
        scroll_layout.setContentsMargins(10, 10, 10, 10)

        cards = [
            ("Сотрудники", "Просмотр и управление базой данных сотрудников."),
            ("Должности", "Просмотр и редактирование должностей."),
            ("Услуги", "Создание и управление услугами терм."),
            ("Клиенты", "Просмотр и редактирование базы клиентов."),
            ("Брони", "Подтверждение и управление бронями."),
            ("Оплаты", "Просмотр и обработка платежей.")
        ]

        card_width = 240
        card_height = 130

        for i, (title, desc) in enumerate(cards):
            card = QFrame()
            card.setFixedSize(card_width, card_height)
            card.setStyleSheet("""
                QFrame {
                    background-color: #191919;
                    border-radius: 14px;
                    border: 1px solid rgba(255, 255, 255, 0.05);
                }
                QFrame:hover {
                    background-color: #202020;
                    border: 1px solid rgba(255, 255, 255, 0.1);
                }
            """)

            vbox = QVBoxLayout(card)
            vbox.setContentsMargins(14, 14, 14, 14)
            vbox.setSpacing(6)

            lbl_title = QLabel(title)
            lbl_title.setFont(QtGui.QFont("Segoe UI", 12, QtGui.QFont.Weight.Bold))
            lbl_title.setStyleSheet("color: #ffffff;")

            lbl_desc = QLabel(desc)
            lbl_desc.setFont(QtGui.QFont("Segoe UI", 9))
            lbl_desc.setStyleSheet("color: #aaaaaa;")
            lbl_desc.setWordWrap(True)

            vbox.addWidget(lbl_title)
            vbox.addWidget(lbl_desc)

            shadow = QtWidgets.QGraphicsDropShadowEffect()
            shadow.setBlurRadius(10)
            shadow.setXOffset(0)
            shadow.setYOffset(2)
            shadow.setColor(QtGui.QColor(0, 0, 0, 160))
            card.setGraphicsEffect(shadow)

            scroll_layout.addWidget(card, i // 2, i % 2)

        scroll_area.setWidget(scroll_content)
        home_layout.addWidget(scroll_area)
        self.stack.addWidget(home_widget)

        # Table widgets
        self.table_widgets = {}
        for table, display_name, cols in tables:
            if table in ("main", "export"):
                continue
            w = DBTableWidget(self.conn, table, headers_map.get(table, []), headers_display_map.get(table, []))
            self.stack.addWidget(w)
            self.table_widgets[table] = w

        self.menu_buttons["main"].setChecked(True)
        self.switch_tab("main")

    def switch_tab(self, table_name):
        if self.current_table == table_name:
            return

        for t, btn in self.menu_buttons.items():
            btn.setChecked(t == table_name)

        self.current_table = table_name

        if table_name == "main":
            self.stack.setCurrentIndex(0)
            return
        elif table_name == "export":
            # Export tab logic
            for i in range(self.stack.count()):
                widget = self.stack.widget(i)
                if hasattr(widget, "objectName") and widget.objectName() == "export_widget":
                    self.stack.setCurrentWidget(widget)
                    return

            export_widget = QWidget()
            export_widget.setObjectName("export_widget")
            export_layout = QVBoxLayout(export_widget)
            export_layout.setContentsMargins(60, 60, 60, 60)
            export_layout.setSpacing(20)

            card = QFrame()
            card.setStyleSheet("""
                QFrame {
                    background-color: #151515;
                    border-radius: 16px;
                    border: 1px solid rgba(255, 255, 255, 0.07);
                }
            """)

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(30, 30, 30, 30)
            card_layout.setSpacing(20)

            lbl_title = QLabel("Данные для финансовой отчетности")
            lbl_title.setFont(QtGui.QFont("Segoe UI", 14, QtGui.QFont.Weight.Bold))
            lbl_title.setStyleSheet("color: white;")
            card_layout.addWidget(lbl_title)

            line = QFrame()
            line.setFrameShape(QFrame.Shape.HLine)
            line.setStyleSheet("color: rgba(255,255,255,0.08);")
            card_layout.addWidget(line)

            self.chk_bookings = QtWidgets.QCheckBox("Экспорт бронирований")
            self.chk_payments = QtWidgets.QCheckBox("Экспорт оплат")

            for chk in (self.chk_bookings, self.chk_payments):
                chk.setStyleSheet("""
                    QCheckBox {
                        color: #e0e0e0;
                        font-size: 11.5pt;
                        spacing: 8px;
                    }
                    QCheckBox::indicator {
                        width: 18px;
                        height: 18px;
                        border-radius: 4px;
                        border: 1px solid rgba(255, 255, 255, 0.15);
                        background: #121212;
                    }
                    QCheckBox::indicator:checked {
                        background-color: #3a8ef6;
                        border: none;
                    }
                """)
                card_layout.addWidget(chk)

            lbl_period = QLabel("Выберите период:")
            lbl_period.setStyleSheet("color: #cccccc; font-size: 10pt; margin-top: 10px;")

            self.cmb_period = QComboBox()
            self.cmb_period.addItems(["За день", "За неделю", "За месяц"])
            self.cmb_period.setStyleSheet("""
                QComboBox {
                    background-color: #202020;
                    color: white;
                    border-radius: 8px;
                    padding: 6px 12px;
                    font-size: 10.5pt;
                }
                QComboBox:hover {
                    background-color: #2a2a2a;
                }
            """)

            card_layout.addWidget(lbl_period)
            card_layout.addWidget(self.cmb_period)

            self.btn_export = QPushButton("Экспорт")
            self.btn_export.setCursor(QtGui.QCursor(Qt.CursorShape.PointingHandCursor))
            self.btn_export.setFixedWidth(120)
            self.btn_export.setStyleSheet("""
                QPushButton {
                    background-color: #1f1f1f;
                    color: #f0f0f0;
                    border-radius: 10px;
                    padding: 8px 16px;
                    font-size: 11pt;
                }
                QPushButton:hover {
                    background-color: #2b2b2b;
                }
                QPushButton:pressed {
                    background-color: #111;
                }
            """)
            self.btn_export.clicked.connect(self.export_data)

            card_layout.addSpacing(10)
            card_layout.addWidget(self.btn_export, alignment=Qt.AlignmentFlag.AlignRight)

            export_layout.addWidget(card)
            export_layout.addStretch()

            self.stack.addWidget(export_widget)
            self.stack.setCurrentWidget(export_widget)
            return

        else:
            widget = self.table_widgets.get(table_name)
            if widget:
                self.stack.setCurrentWidget(widget)
                widget.load_data()

    def export_data(self):
        import datetime
        period = self.cmb_period.currentText()
        today = datetime.date.today()

        if "День" in period:
            start = today
        elif "Неделя" in period:
            start = today - datetime.timedelta(days=7)
        else:
            start = today - datetime.timedelta(days=30)

        export_dir = os.path.join(os.getcwd(), "export")
        if not os.path.exists(export_dir):
            os.makedirs(export_dir)

        file_name = f"export_{today.strftime('%Y-%m-%d_%H%M%S')}.txt"
        file_path = os.path.join(export_dir, file_name)

        export_text = f"""
        ========================================
        ОТЧЁТ ТЕРМЫ SLY
        ========================================
        Дата экспорта: {today}
        Период: {period}
        ========================================

        """

        try:
            if not self.conn.is_connected():
                self.conn.reconnect()

            cur = self.conn.cursor(dictionary=True)

            if self.chk_bookings.isChecked():
                cur.execute("""
                    SELECT service_id, COUNT(*) AS count
                    FROM bookings
                    WHERE DATE(start_datetime) >= %s
                    GROUP BY service_id
                """, (start,))
                bookings = cur.fetchall()
                export_text += "📊 БРОНИРОВАНИЯ:\n"
                export_text += "-" * 40 + "\n"
                total_bookings = sum(r["count"] for r in bookings)
                export_text += f"Всего бронирований: {total_bookings}\n"
                export_text += "Востребованность процедур:\n"
                for row in bookings:
                    export_text += f"  • Услуга ID {row['service_id']}: {row['count']}\n"
                export_text += "\n"

            if self.chk_payments.isChecked():
                cur.execute("""
                    SELECT SUM(amount) AS total FROM payments
                    WHERE DATE(payment_date) >= %s
                """, (start,))
                result = cur.fetchone()
                total = result["total"] or 0
                export_text += "ОПЛАТЫ:\n"
                export_text += "-" * 40 + "\n"
                export_text += f"Общая выручка: {total:.2f} ₽\n"

            cur.close()

            with open(file_path, "w", encoding="utf-8") as f:
                f.write(export_text)

            QMessageBox.information(self, "Экспорт завершён",
                                   f"Данные успешно экспортированы в файл:\n{file_path}")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка экспорта", f"Не удалось выполнить экспорт:\n{e}")