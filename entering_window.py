from PyQt6 import QtCore, QtGui, QtWidgets


class LoginWindow(QtWidgets.QMainWindow):
    switch_to_registration = QtCore.pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Термы SLY - Вход")
        self.resize(450, 600)
        self.setStyleSheet("background-color: #0f0f0f;")

        central = QtWidgets.QWidget()
        self.setCentralWidget(central)

        main_layout = QtWidgets.QVBoxLayout(central)
        main_layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

        card = QtWidgets.QFrame()
        card.setFixedSize(380, 520)
        card.setStyleSheet("""
            QFrame {
                background-color: #161616;
                border-radius: 16px;
            }
        """)

        card_layout = QtWidgets.QVBoxLayout(card)
        card_layout.setContentsMargins(30, 30, 30, 30)
        card_layout.setSpacing(18)

        top_row = QtWidgets.QHBoxLayout()
        title = QtWidgets.QLabel("Термы SLY")
        title_font = QtGui.QFont("Segoe UI", 22, QtGui.QFont.Weight.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #f5f5f5;")

        avatar_btn = QtWidgets.QPushButton()
        avatar_btn.setFixedSize(36, 36)
        avatar_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.07);
                border-radius: 18px;
                border: none;
            }
        """)

        icon_label = QtWidgets.QLabel("▲")
        icon_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        avatar_layout = QtWidgets.QHBoxLayout(avatar_btn)
        avatar_layout.setContentsMargins(0, 0, 0, 0)
        avatar_layout.addWidget(icon_label)

        top_row.addWidget(title)
        top_row.addStretch()
        top_row.addWidget(avatar_btn)
        card_layout.addLayout(top_row)

        def make_field(label, placeholder, password=False):
            box = QtWidgets.QVBoxLayout()
            lbl = QtWidgets.QLabel(label)
            lbl.setStyleSheet("color: #cffcfc; font-size: 11pt;")
            inp = QtWidgets.QLineEdit()
            inp.setPlaceholderText(placeholder)
            if password:
                inp.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)
            inp.setFixedHeight(42)
            inp.setStyleSheet("""
                QLineEdit {
                    background-color: rgba(255,255,255,0.04);
                    border: 1px solid rgba(255,255,255,0.07);
                    border-radius: 10px;
                    padding-left: 12px;
                    color: #eaeaea;
                    font-size: 11pt;
                }
                QLineEdit:focus {
                    border: 1px solid rgba(255,255,255,0.15);
                }
            """)
            box.addWidget(lbl)
            box.addWidget(inp)
            return box, inp

        form = QtWidgets.QVBoxLayout()
        form.setSpacing(15)

        email_box, self.email_input = make_field("E-mail", "example@mail.ru")
        pass_box, self.password_input = make_field("Пароль", "Введите пароль", password=True)

        form.addLayout(email_box)
        form.addLayout(pass_box)

        self.show_password_cb = QtWidgets.QCheckBox("Показать пароль")
        self.show_password_cb.setStyleSheet("color: #cfcfcf; font-size: 10pt;")
        self.show_password_cb.stateChanged.connect(self._toggle_password_visibility)
        form.addWidget(self.show_password_cb)

        card_layout.addLayout(form)

        self.login_btn = QtWidgets.QPushButton("Войти")
        self.login_btn.setFixedHeight(50)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #444, stop:1 #555);
                color: #f2f2f2;
                border-radius: 10px;
                font-size: 13pt;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #6a6a6a;
            }
        """)
        card_layout.addWidget(self.login_btn)

        link = QtWidgets.QLabel(
            'У вас нет аккаунта? <a href="#" style="color:#f5f5f5;text-decoration:none;"><b>Зарегистрироваться</b></a>'
        )
        link.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        link.setStyleSheet("color: #bdbdbd; font-size: 10pt;")
        link.setTextFormat(QtCore.Qt.TextFormat.RichText)
        link.setTextInteractionFlags(QtCore.Qt.TextInteractionFlag.TextBrowserInteraction)
        link.linkActivated.connect(self.open_registration)
        card_layout.addWidget(link)

        main_layout.addWidget(card)

    def open_registration(self):
        from registration_window import RegistrationWindow
        self.reg_window = RegistrationWindow()
        self.reg_window.show()
        self.close()

    def _toggle_password_visibility(self, state):
        if state == QtCore.Qt.CheckState.Checked.value:
            self.password_input.setEchoMode(QtWidgets.QLineEdit.EchoMode.Normal)
        else:
            self.password_input.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)