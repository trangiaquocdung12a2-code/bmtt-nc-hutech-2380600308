import sys, requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from ui.classical import Ui_ClassicalCipher

class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_ClassicalCipher()
        self.ui.setupUi(self, "TRANSPOSITION CIPHER")
        self.ui.btn_encrypt.clicked.connect(self.call_api_encrypt)
        self.ui.btn_decrypt.clicked.connect(self.call_api_decrypt)

    def call_api_encrypt(self):
        url = "http://127.0.0.1:5000/api/transposition/encrypt"
        payload = {"plain_text": self.ui.txt_plain_text.toPlainText(), "key": self.ui.txt_key.text()}
        try:
            res = requests.post(url, json=payload)
            if res.status_code == 200:
                self.ui.txt_cipher_text.setText(res.json()["encrypted_message"])
                QMessageBox.information(self, "Info", "Encrypted Successfully")
        except Exception as e:
            print("Error:", e)

    def call_api_decrypt(self):
        url = "http://127.0.0.1:5000/api/transposition/decrypt"
        payload = {"cipher_text": self.ui.txt_cipher_text.toPlainText(), "key": self.ui.txt_key.text()}
        try:
            res = requests.post(url, json=payload)
            if res.status_code == 200:
                self.ui.txt_plain_text.setText(res.json()["decrypted_message"])
                QMessageBox.information(self, "Info", "Decrypted Successfully")
        except Exception as e:
            print("Error:", e)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
