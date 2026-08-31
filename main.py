import mysql.connector
from datetime import datetime
from PyQt6 import QtWidgets
from PyQt6.QtWidgets import QMessageBox
from entering_window import LoginWindow
from registration_window import RegistrationWindow
from sort_window import EmployeesWindow
from client_window import ClientWindow
import sys


class Controller:
    def __init__(self):
        self.conn = self.connect_db()
        self.login = LoginWindow()
        self.registration = RegistrationWindow()
        self.sort = None
        self.client = None

        self.registration.switch_to_login.connect(self.show_login)
        self.login.login_btn.clicked.connect(self.check_login)
        self.registration.register_attempt.connect(self.register_user)

        self.login.show()

    def connect_db(self):
        try:
            conn = mysql.connector.connect(
                host="localhost",
                user="pyuser",
                password="mypassword123",
                database="thermal_complex"
            )
            print("Подключение к базе данных установлено")
            return conn
        except mysql.connector.Error as err:
            self.show_message("Ошибка подключения", text=f"Не удалось подключиться к БД:\n{err}", icon="critical")
            sys.exit(1)

    def show_message(self, title, text, icon="info"):
        msg = QMessageBox()
        if icon == "warning":
            msg.setIcon(QMessageBox.Icon.Warning)
        elif icon == "critical":
            msg.setIcon(QMessageBox.Icon.Critical)
        else:
            msg.setIcon(QMessageBox.Icon.Information)

        msg.setWindowTitle(title)
        msg.setText(text)
        msg.setStyleSheet("""
            QMessageBox {
                background-color: #1c1c1c;
                color: #ffffff;
                font-size: 11pt;
            }
            QMessageBox QLabel {
                color: #ffffff;
            }
            QPushButton {
                background-color: #444;
                color: #fff;
                border-radius: 6px;
                padding: 6px 14px;
                font-size: 10pt;
            }
            QPushButton:hover {
                background-color: #666;
            }
        """)
        msg.exec()

    def show_login(self):
        self.registration.close()
        self.login.show()

    def show_registration(self):
        self.login.close()
        self.registration.show()

    def check_login(self):
        email = self.login.email_input.text().strip()
        password = self.login.password_input.text().strip()

        if not email or not password:
            self.show_message(title="Ошибка", text="Введите логин и пароль.", icon="warning")
            return

        cursor = self.conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM clients WHERE email=%s AND password_hash=%s", (email, password))
        client = cursor.fetchone()

        if client:
            self.login.close()
            self.client = ClientWindow(self.conn, client['client_id'])
            self.client.show()
            return

        cursor.execute("SELECT * FROM employees WHERE email=%s AND password_hash=%s", (email, password))
        employee = cursor.fetchone()

        if employee:
            self.login.close()
            self.sort = EmployeesWindow(self.conn)
            self.sort.show()
            return

        self.show_message(title="Ошибка", text="Неверный логин или пароль.", icon="warning")
        cursor.close()

    def register_user(self):
        data = {
            "last_name": self.registration.last_name_input.text().strip(),
            "first_name": self.registration.first_name_input.text().strip(),
            "middle_name": self.registration.middle_name_input.text().strip(),
            "phone": self.registration.phone_input.text().strip(),
            "email": self.registration.email_input.text().strip(),
            "password": self.registration.password_input.text().strip(),
            "confirm": self.registration.confirm_input.text().strip(),
        }

        if not all(data.values()):
            self.show_message(title="Ошибка", text="Все поля обязательны для заполнения.", icon="warning")
            return

        if data["password"] != data["confirm"]:
            self.show_message(title="Ошибка", text="Пароли не совпадают.", icon="warning")
            return

        cursor = self.conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM clients WHERE email=%s OR phone=%s", (data["email"], data["phone"]))

        if cursor.fetchone():
            self.show_message(title="Ошибка", text="Пользователь с таким e-mail или телефоном уже существует.", icon="warning")
            cursor.close()
            return

        try:
            registration_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute("""
                INSERT INTO clients (last_name, first_name, middle_name, phone, email, password_hash, registration_date)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                data["last_name"], data["first_name"], data["middle_name"],
                data["phone"], data["email"], data["password"], registration_date
            ))
            self.conn.commit()
            cursor.close()
            self.show_message(title="Успех", text="Регистрация прошла успешно!")
            self.registration.close()
            self.login.show()
        except mysql.connector.Error as err:
            self.show_message(title="Ошибка БД", text=f"Ошибка при добавлении пользователя:\n{err}", icon="critical")
            cursor.close()

    def closeEvent(self, event):
        if self.conn and self.conn.is_connected():
            self.conn.close()


def main():
    app = QtWidgets.QApplication(sys.argv)
    controller = Controller()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()