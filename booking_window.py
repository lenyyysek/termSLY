from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QPushButton, QComboBox, QDateTimeEdit, QCheckBox, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QCursor
from datetime import timedelta, datetime
import os


class BookingWindow(QMainWindow):
    def __init__(self, conn, client_id, service_name, start_datetime=None):
        super().__init__()
        self.conn = conn
        self.client_id = client_id
        self.service_name = service_name
        self.service_id = None
        self.price = 0
        self.start_datetime = start_datetime - timedelta(
            hours=datetime.now().hour,
            minutes=datetime.now().minute
        ) if start_datetime else datetime.now()
        self.payment_method = None
        self.employee_id = None
        self.employees = []

        self.setWindowTitle("Термы SLY - Бронирование")
        self.setFixedSize(400, 400)
        self.setStyleSheet("background-color: #0f0f0f; color: white;")

        self._load_service_data()
        self._load_employees()
        self._build_ui()

    def _load_service_data(self):
        try:
            cur = self.conn.cursor(dictionary=True)
            cur.execute("""
                SELECT service_id, price
                FROM services
                WHERE service_name=%s AND is_active=TRUE
            """, (self.service_name,))
            row = cur.fetchone()
            cur.close()

            if row:
                self.service_id = row['service_id']
                self.price = float(row['price'])
            else:
                QMessageBox.warning(self, "Ошибка", "Услуга не найдена или не активна.")
                self.close()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при загрузке услуги:\n{e}")
            self.close()

    def _load_employees(self):
        try:
            cur = self.conn.cursor(dictionary=True)
            cur.execute("""
                SELECT employee_id, last_name, first_name
                FROM employees
                ORDER BY last_name, first_name
            """)
            rows = cur.fetchall()
            cur.close()
            self.employees = rows

        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Не удалось загрузить сотрудников:\n{e}")
            self.employees = []

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        layout.addWidget(QLabel(f"Услуга: {self.service_name}", font=QFont("Segoe UI", 14)))
        layout.addWidget(QLabel(f"Стоимость: {self.price:.2f} ₽", font=QFont("Segoe UI", 12)))

        layout.addWidget(QLabel("Дата и время:", font=QFont("Segoe UI", 12)))
        self.dt_edit = QDateTimeEdit()
        self.dt_edit.setDateTime(self.start_datetime)
        self.dt_edit.setCalendarPopup(True)
        self.dt_edit.setReadOnly(True)
        layout.addWidget(self.dt_edit)

        layout.addWidget(QLabel("Сотрудник:", font=QFont("Segoe UI", 12)))
        self.cmb_employee = QComboBox()

        try:
            cur = self.conn.cursor()
            cur.execute("SELECT CONCAT(last_name, ' ', first_name, ' ', middle_name) FROM employees")
            employees = [row[0] for row in cur.fetchall()]
            self.cmb_employee.addItems(employees)
            cur.close()

        except Exception as e:
            QMessageBox.warning(self, "Внимание", f"Не удалось загрузить сотрудников:\n{e}")

        layout.addWidget(self.cmb_employee)

        layout.addWidget(QLabel("Способ оплаты:", font=QFont("Segoe UI", 12)))
        self.cmb_payment = QComboBox()
        self.cmb_payment.addItems(["Наличные", "Карта банка", "СБП"])
        layout.addWidget(self.cmb_payment)

        self.chk_paid = QCheckBox(f"К оплате ({self.price:.2f} ₽)")
        layout.addWidget(self.chk_paid)

        btn_layout = QHBoxLayout()

        self.btn_save = QPushButton("Сохранить")
        self.btn_save.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_save.clicked.connect(self.save_booking)
        btn_layout.addWidget(self.btn_save)

        self.btn_cancel = QPushButton("Отмена")
        self.btn_cancel.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_cancel.clicked.connect(self.close)
        btn_layout.addWidget(self.btn_cancel)

        layout.addLayout(btn_layout)

    def save_booking(self):
        status = 'ожидает'
        is_paid = self.chk_paid.isChecked()

        method_map = {
            "Наличные": "наличные",
            "Карта банка": "карта",
            "СБП": "онлайн"
        }
        payment_method = method_map.get(self.cmb_payment.currentText(), "наличные")

        start_dt = self.dt_edit.dateTime().toPyDateTime()

        employee_id = None
        employee_name = None

        if hasattr(self, "cmb_employee"):
            employee_text = self.cmb_employee.currentText()
            if employee_text:
                employee_name = employee_text
                try:
                    cur = self.conn.cursor(dictionary=True)
                    cur.execute("""
                        SELECT employee_id FROM employees
                        WHERE CONCAT(last_name, ' ', first_name, ' ', middle_name) = %s
                    """, (employee_text,))
                    row = cur.fetchone()
                    if row:
                        employee_id = row['employee_id']
                    cur.close()
                except Exception as e:
                    QMessageBox.warning(self, "Внимание", f"Не удалось определить сотрудника:\n{e}")

        try:
            cur = self.conn.cursor()
            cur.execute("SELECT duration FROM services WHERE service_id = %s", (self.service_id,))
            duration_min = cur.fetchone()[0]
            cur.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось получить длительность услуги:\n{e}")
            return

        end_dt = start_dt + timedelta(minutes=duration_min)

        try:
            cur = self.conn.cursor(dictionary=True)
            cur.execute("""
                SELECT COUNT(*) AS cnt
                FROM bookings b
                WHERE b.status != 'отменено'
                AND (
                    (b.service_id = %s AND b.start_datetime < %s AND b.start_datetime > %s)
                    OR
                    (b.employee_id = %s AND b.start_datetime < %s AND b.start_datetime > %s)
                )
            """, (self.service_id, end_dt, start_dt, employee_id, end_dt, start_dt))
            row = cur.fetchone()
            cur.close()

            if row['cnt'] > 0:
                QMessageBox.warning(self, "Ошибка", "Выбранная услуга или сотрудник уже заняты на это время.")
                return

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось проверить занятость:\n{e}")
            return

        try:
            cur = self.conn.cursor()
            cur.execute("""
                INSERT INTO bookings (client_id, service_id, employee_id, start_datetime, status, is_paid, amount)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (self.client_id, self.service_id, employee_id, start_dt, status, is_paid, self.price))
            booking_id = cur.lastrowid
            self.conn.commit()
            cur.close()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить бронирование:\n{e}")
            return

        if is_paid:
            try:
                cur = self.conn.cursor()
                cur.execute("""
                    INSERT INTO payments (booking_id, amount, method, status)
                    VALUES (%s, %s, %s, %s)
                """, (booking_id, self.price, payment_method, 'успешно'))
                self.conn.commit()
                cur.close()

            except Exception as e:
                QMessageBox.warning(self, "Внимание", f"Бронирование сохранено, но оплата не записана:\n{e}")

        try:
            receipts_dir = "receipts"
            os.makedirs(receipts_dir, exist_ok=True)

            receipt_filename = os.path.join(receipts_dir, f"receipt_{booking_id}.txt")

            with open(receipt_filename, "w", encoding="utf-8") as f:
                f.write("Термы SLY\n")
                f.write(f"Бронирование №{booking_id}\n")
                f.write(f"Клиент ID: {self.client_id}\n")
                f.write(f"Услуга: {self.service_name}\n")
                f.write(f"Сотрудник: {employee_name or 'Не указан'}\n")
                f.write(f"Дата и время: {start_dt.strftime('%d.%m.%Y %H:%M')}\n")
                f.write(f"Стоимость: {self.price:.2f} ₽\n")
                f.write(f"Оплата: {'Да' if is_paid else 'Нет'} ({payment_method})\n")
                f.write("\n")

            QMessageBox.information(self, "Успешно", f"Бронирование сохранено.\nЧек: {receipt_filename}")

        except Exception as e:
            QMessageBox.warning(self, "Внимание", f"Бронирование сохранено, но чек не создан:\n{e}")

        self.close()