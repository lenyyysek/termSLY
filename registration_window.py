from PyQt6 import QtCore, QtGui, QtWidgets


class TermsWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Пользовательское соглашение")
        self.resize(450, 600)
        self.setStyleSheet("background-color: #111; color: #f5f5f5;")

        central = QtWidgets.QWidget()
        self.setCentralWidget(central)

        layout = QtWidgets.QVBoxLayout(central)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QtWidgets.QLabel("Пользовательское соглашение")
        title.setFont(QtGui.QFont("Segoe UI", 20, QtGui.QFont.Weight.Bold))
        layout.addWidget(title)

        text_edit = QtWidgets.QTextEdit()
        text_edit.setReadOnly(True)
        text_edit.setStyleSheet("""
            QTextEdit {
                background-color: #1c1c1c;
                border-radius: 8px;
                border: 1px solid rgba(255, 255, 255, 0.1);
                color: #eaeaea;
                font-size: 11pt;
                padding: 12px;
            }
        """)
        text_edit.setPlainText("""
Настоящее пользовательское соглашение регулирует использование приложения Termy SLY.

1. Пользователь обязуется предоставлять достоверные данные при регистрации.
2. Администрация не несет ответственности за действия пользователя.
3. Используя приложение, вы соглашаетесь на обработку персональных данных.
4. Нарушение условий может повлечь блокировку учетной записи.

Нажимая "Зарегистрироваться", вы подтверждаете согласие с данными условиями.
        """)
        layout.addWidget(text_edit)

        close_btn = QtWidgets.QPushButton("Закрыть")
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #333;
                color: #f5f5f5;
                border-radius: 8px;
                font-size: 11pt;
            }
            QPushButton:hover {
                background-color: #555;
            }
        """)
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)


class RegistrationWindow(QtWidgets.QMainWindow):
    switch_to_login = QtCore.pyqtSignal()
    register_attempt = QtCore.pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Термы SLY - Регистрация")  # ← изменено
        self.resize(530, 600)
        self.setStyleSheet("background-color: #0f0f0f;")

        central = QtWidgets.QWidget()
        self.setCentralWidget(central)

        layout = QtWidgets.QVBoxLayout(central)
        layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        layout.setContentsMargins(20, 20, 20, 20)

        scroll = QtWidgets.QScrollArea()
        scroll.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; }")
        layout.addWidget(scroll)

        scroll_content = QtWidgets.QWidget()
        scroll.setWidget(scroll_content)

        main_layout = QtWidgets.QVBoxLayout(scroll_content)
        main_layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop)
        main_layout.setSpacing(25)

        card = QtWidgets.QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #161616;
                border-radius: 16px;
            }
        """)

        card_layout = QtWidgets.QVBoxLayout(card)
        card_layout.setContentsMargins(35, 35, 35, 35)
        card_layout.setSpacing(18)

        title = QtWidgets.QLabel("Регистрация клиента")
        title_font = QtGui.QFont("Segoe UI", 22, QtGui.QFont.Weight.Bold)
        title.setFont(title_font)
        title.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #f5f5f5; margin-bottom: 15px;")
        card_layout.addWidget(title)

        def make_field(label, placeholder, password=False):
            box = QtWidgets.QVBoxLayout()
            lbl = QtWidgets.QLabel(label)
            lbl.setStyleSheet("color: #cffcfc; font-size: 11pt; margin-bottom: 4px;")
            inp = QtWidgets.QLineEdit()
            inp.setPlaceholderText(placeholder)
            if password:
                inp.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)
            inp.setFixedHeight(45)
            inp.setStyleSheet("""
                QLineEdit {
                    background-color: rgba(255, 255, 255, 0.06);
                    border: 1px solid rgba(255, 255, 255, 0.08);
                    border-radius: 10px;
                    padding-left: 12px;
                    color: #eaeaea;
                    font-size: 11pt;
                }
                QLineEdit:focus {
                    border: 1px solid rgba(255, 255, 255, 0.25);
                }
            """)
            box.addWidget(lbl)
            box.addWidget(inp)
            return box, inp

        form = QtWidgets.QVBoxLayout()
        form.setSpacing(18)

        b1, self.last_name_input = make_field("Фамилия", "Введите фамилию")
        b2, self.first_name_input = make_field("Имя", "Введите имя")
        b3, self.middle_name_input = make_field("Отчество", "Введите отчество")
        b4, self.phone_input = make_field("Телефон", "+7XXXXXXXXXXX")
        b5, self.email_input = make_field("E-mail", "example@mail.ru")
        b6, self.password_input = make_field("Пароль", "Введите пароль", password=True)
        b7, self.confirm_input = make_field("Подтвердите пароль", "Повторите пароль", password=True)

        for box in [b1, b2, b3, b4, b5, b6, b7]:
            form.addLayout(box)

        card_layout.addLayout(form)

        terms_layout = QtWidgets.QHBoxLayout()
        self.agree_checkbox = QtWidgets.QCheckBox()
        self.agree_checkbox.setStyleSheet("QCheckBox { spacing: 8px; }")

        terms_label = QtWidgets.QLabel(
            'Принимая <a href="#" style="color:#66aaaf;">условия пользовательского соглашения</a>'
        )
        terms_label.setOpenExternalLinks(False)
        terms_label.setTextInteractionFlags(QtCore.Qt.TextInteractionFlag.TextBrowserInteraction)
        terms_label.linkActivated.connect(self.open_terms)
        terms_label.setStyleSheet("color: #ccc; font-size: 10.5pt;")

        terms_layout.addWidget(self.agree_checkbox)
        terms_layout.addWidget(terms_label)
        card_layout.addLayout(terms_layout)

        self.register_btn = QtWidgets.QPushButton("Зарегистрироваться")
        self.register_btn.setFixedHeight(50)
        self.register_btn.setStyleSheet("""
            QPushButton {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4a4a4a, stop:1 #6a6a6a);
                color: #f5f5f5;
                border-radius: 10px;
                font-size: 13pt;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #808080;
            }
        """)
        self.register_btn.clicked.connect(self.on_register_clicked)
        card_layout.addWidget(self.register_btn)

        self.message_label = QtWidgets.QLabel("")
        self.message_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.message_label.setStyleSheet("color: #f5f5f5; font-size: 10.5pt; padding: 4px;")
        card_layout.addWidget(self.message_label)

        link = QtWidgets.QLabel(
            'Уже есть аккаунт? <a href="#" style="color:#f5f5f5;text-decoration:none;"><b>Войти</b></a>'
        )
        link.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        link.setStyleSheet("color: #bdbdbd; font-size: 10pt; margin-top: 8px;")
        link.setTextFormat(QtCore.Qt.TextFormat.RichText)
        link.setTextInteractionFlags(QtCore.Qt.TextInteractionFlag.TextBrowserInteraction)
        link.linkActivated.connect(self.go_to_login)  # ← изменено
        card_layout.addWidget(link)

        shadow = QtWidgets.QGraphicsDropShadowEffect()
        shadow.setBlurRadius(40)
        shadow.setOffset(0, 10)
        shadow.setColor(QtGui.QColor(0, 0, 0, 160))
        card.setGraphicsEffect(shadow)

        main_layout.addWidget(card)

    def open_terms(self):
        self.terms_window = TermsWindow()
        self.terms_window.show()

    def on_register_clicked(self):
        if not self.agree_checkbox.isChecked():
            msg = QtWidgets.QMessageBox(self)
            msg.setIcon(QtWidgets.QMessageBox.Icon.Warning)
            msg.setWindowTitle("Внимание")
            msg.setText("Чтобы продолжить, необходимо принять условия пользовательского соглашения.")
            msg.exec()
            return

        self.register_attempt.emit()

    def go_to_login(self):
        self.close()
        from entering_window import LoginWindow
        self.login_window = LoginWindow()
        self.login_window.show()