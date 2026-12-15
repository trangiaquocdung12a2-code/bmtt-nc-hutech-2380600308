import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from ui.rsa import Ui_MainWindow
import requests

class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.ui.btn_gen_keys.clicked.connect(self.call_api_gen_keys)
        self.ui.btn_encrypt.clicked.connect(self.call_api_encrypt)
        self.ui.btn_decrypt.clicked.connect(self.call_api_decrypt)
        self.ui.btn_sign.clicked.connect(self.call_api_sign)
        self.ui.btn_verify.clicked.connect(self.call_api_verify)

    def call_api_gen_keys(self):
        try:
            response = requests.get("http://127.0.0.1:5000/api/rsa/generate_keys")
            if response.status_code == 200:
                QMessageBox.information(self, "Info", response.json()["message"])
        except Exception as e:
            print("Error:", e)

    def call_api_encrypt(self):
        payload = {"message": self.ui.txt_plain_text.toPlainText(), "key_type": "public"}
        try:
            response = requests.post("http://127.0.0.1:5000/api/rsa/encrypt", json=payload)
            if response.status_code == 200:
                self.ui.txt_cipher_text.setText(response.json()["encrypted_message"])
                QMessageBox.information(self, "Info", "Encrypted Successfully")
        except Exception as e:
            print("Error:", e)

    def call_api_decrypt(self):
        payload = {"ciphertext": self.ui.txt_cipher_text.toPlainText(), "key_type": "private"}
        try:
            response = requests.post("http://127.0.0.1:5000/api/rsa/decrypt", json=payload)
            if response.status_code == 200:
                self.ui.txt_plain_text.setText(response.json()["decrypted_message"])
                QMessageBox.information(self, "Info", "Decrypted Successfully")
        except Exception as e:
            print("Error:", e)

    def call_api_sign(self):
        payload = {"message": self.ui.txt_info.toPlainText()}
        try:
            response = requests.post("http://127.0.0.1:5000/api/rsa/sign", json=payload)
            if response.status_code == 200:
                self.ui.txt_sign.setText(response.json()["signature"])
                QMessageBox.information(self, "Info", "Signed Successfully")
        except Exception as e:
            print("Error:", e)

    def call_api_verify(self):
        payload = {"message": self.ui.txt_info.toPlainText(), "signature": self.ui.txt_sign.toPlainText()}
        try:
            response = requests.post("http://127.0.0.1:5000/api/rsa/verify", json=payload)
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
