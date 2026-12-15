import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from ui.ecc import Ui_MainWindow
import requests

class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.ui.btn_gen_keys.clicked.connect(self.call_api_gen_keys)
        self.ui.btn_sign.clicked.connect(self.call_api_sign)
        self.ui.btn_verify.clicked.connect(self.call_api_verify)

    def call_api_gen_keys(self):
        try:
            response = requests.get("http://127.0.0.1:5000/api/ecc/generate_keys")
            if response.status_code == 200:
                QMessageBox.information(self, "Info", response.json()["message"])
        except Exception as e:
            print("Error:", e)

    def call_api_sign(self):
        payload = {"message": self.ui.txt_info.toPlainText()}
        try:
            response = requests.post("http://127.0.0.1:5000/api/ecc/sign", json=payload)
            if response.status_code == 200:
                self.ui.txt_sign.setText(response.json()["signature"])
                QMessageBox.information(self, "Info", "Signed Successfully")
        except Exception as e:
            print("Error:", e)

    def call_api_verify(self):
        payload = {"message": self.ui.txt_info.toPlainText(), "signature": self.ui.txt_sign.toPlainText()}
        try:
            response = requests.post("http://127.0.0.1:5000/api/ecc/verify", json=payload)
            if response.status_code == 200:
                msg = "Verified Successfully" if response.json()["is_verified"] else "Verified Fail"
                QMessageBox.information(self, "Info", msg)
        except Exception as e:
            print("Error:", e)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
