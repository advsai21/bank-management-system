from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTextEdit, QInputDialog, QMessageBox, QDialog, QLabel,
    QLineEdit, QFormLayout
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import bankcore


class BankApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.bank = bankcore.Bank()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("🏦 Quantum Bank System")
        self.setGeometry(200, 100, 850, 600)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0E0E10;
            }
            QPushButton {
                background-color: rgba(0, 255, 204, 25);
                color: #00FFFF;
                border: 2px solid #00FFFF;
                border-radius: 12px;
                font-family: 'Segoe UI';
                font-weight: bold;
                font-size: 14px;
                padding: 8px 14px;
            }
            QPushButton:hover {
                background-color: rgba(0, 255, 204, 60);
                border: 2px solid #00E0E0;
                color: white;
            }
            QTextEdit {
                background-color: #1E1E2E;
                color: #00FFCC;
                border: 1px solid #00E0E0;
                border-radius: 8px;
                font-family: Consolas;
                font-size: 12pt;
                padding: 8px;
            }
        """)

        main_widget = QWidget()
        self.setCentralWidget(main_widget)

        layout = QVBoxLayout()
        main_widget.setLayout(layout)

        title = QLabel("🏦 Quantum Bank System Dashboard")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        title.setStyleSheet("color: #00FFFF; margin: 20px;")
        layout.addWidget(title)

        button_layout = QHBoxLayout()
        layout.addLayout(button_layout)

        btns = [
            ("➕ Create Account", self.create_account),
            ("💰 Deposit", self.deposit),
            ("💸 Withdraw", self.withdraw),
            ("📋 View Accounts", self.view_accounts),
            ("🕒 View History", self.view_history),
            ("⚙️ Process Queue", self.process_queue)
        ]

        for text, func in btns:
            btn = QPushButton(text)
            btn.clicked.connect(func)
            button_layout.addWidget(btn)

        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)
        layout.addWidget(self.text_area)

    def log(self, msg):
        self.text_area.append(msg)
        self.text_area.ensureCursorVisible()

    def create_account(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Create Account")
        dialog.setStyleSheet("background-color: #1E1E2E; color: #00FFCC;")

        form = QFormLayout(dialog)
        name_edit = QLineEdit()
        deposit_edit = QLineEdit()
        form.addRow("Account Holder:", name_edit)
        form.addRow("Initial Deposit:", deposit_edit)

        def submit():
            try:
                name = name_edit.text().strip()
                dep = float(deposit_edit.text())
                msg = self.bank.create_account(name, dep)
                self.log(msg)
                dialog.accept()
            except Exception:
                QMessageBox.critical(self, "Error", "Invalid input.")

        submit_btn = QPushButton("Create")
        submit_btn.clicked.connect(submit)
        form.addRow(submit_btn)
        dialog.exec()

    def deposit(self):
        self.transaction_window("Deposit")

    def withdraw(self):
        self.transaction_window("Withdraw")

    def transaction_window(self, ttype):
        dialog = QDialog(self)
        dialog.setWindowTitle(ttype)
        dialog.setStyleSheet("background-color: #1E1E2E; color: #00FFCC;")

        form = QFormLayout(dialog)
        id_edit = QLineEdit()
        amt_edit = QLineEdit()
        form.addRow("Account ID:", id_edit)
        form.addRow(f"{ttype} Amount:", amt_edit)

        def submit():
            try:
                acc_id = int(id_edit.text())
                amt = float(amt_edit.text())
                self.bank.queue_task(ttype, acc_id, amt)
                self.log(f"{ttype} of ${amt:.2f} queued for #{acc_id}")
                dialog.accept()
            except Exception:
                QMessageBox.critical(self, "Error", "Invalid input.")

        btn = QPushButton("Submit")
        btn.clicked.connect(submit)
        form.addRow(btn)
        dialog.exec()

    def process_queue(self):
        logs = self.bank.execute_all()
        if not logs:
            self.log("No queued tasks.")
        else:
            self.log("\n".join(logs))

    def view_accounts(self):
        self.log("\n📋 Account List:")
        accs_found = False
        try:
            for acc in self.bank.accounts:
                accs_found = True
                self.log(f"ID: {acc.id} | Holder: {acc.owner} | Balance: ${acc.balance:.2f}")
        except Exception:
            pass
        if not accs_found:
            self.log("No accounts found.")
        self.log("-" * 60)

    def view_history(self):
        acc_id, ok = QInputDialog.getInt(self, "Transaction History", "Enter Account ID:")
        if not ok:
            return
        acc = self.bank.find(acc_id)
        if not acc:
            QMessageBox.critical(self, "Error", f"Account #{acc_id} not found.")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle(f"Transaction History - #{acc_id}")
        dialog.setStyleSheet("background-color: #1E1E2E; color: #00FFCC;")
        dialog.resize(600, 400)

        layout = QVBoxLayout(dialog)
        text = QTextEdit(dialog)
        text.setReadOnly(True)
        layout.addWidget(text)

        hist_items = []
        try:
            for t in acc.history:
                hist_items.append(t)
        except Exception:
            i = 0
            while True:
                try:
                    hist_items.append(acc.history[i])
                    i += 1
                except Exception:
                    break

        if not hist_items:
            text.append("No transaction history found.")
        else:
            for t in hist_items:
                t_type = getattr(t, "type", "Unknown")
                t_amt = getattr(t, "amount", 0.0)
                t_time = getattr(t, "time", "N/A")
                text.append(f"{t_time}  |  {t_type:<10}  |  ${t_amt:.2f}")

        dialog.exec()


if __name__ == "__main__":
    app = QApplication([])
    window = BankApp()
    window.show()
    app.exec()
