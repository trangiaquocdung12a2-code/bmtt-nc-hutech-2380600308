import sys, requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from ui.combined_sign import Ui_CombinedSign

class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_CombinedSign()
        self.ui.setupUi(self)
        # RSA events
        self.ui.btn_rsa_gen.clicked.connect(lambda: self.gen_keys("rsa"))
        self.ui.btn_rsa_sign.clicked.connect(lambda: self.sign_msg("rsa", self.ui.txt_rsa_info, self.ui.txt_rsa_sign))
        self.ui.btn_rsa_verify.clicked.connect(lambda: self.verify_msg("rsa", self.ui.txt_rsa_info, self.ui.txt_rsa_sign))
        # ECC events
        self.ui.btn_ecc_gen.clicked.connect(lambda: self.gen_keys("ecc"))
        self.ui.btn_ecc_sign.clicked.connect(lambda: self.sign_msg("ecc", self.ui.txt_ecc_info, self.ui.txt_ecc_sign))
        self.ui.btn_ecc_verify.clicked.connect(lambda: self.verify_msg("ecc", self.ui.txt_ecc_info, self.ui.txt_ecc_sign))

    def gen_keys(self, algo):
        try:
            res = requests.get(f"http://127.0.0.1:5000/api/{algo}/generate_keys")
            if res.status_code == 200:
                QMessageBox.information(self, "Info", f"{algo.upper()}: " + res.json()["message"])
        except Exception as e:
            print("Error:", e)

    def sign_msg(self, algo, txt_info, txt_sign):
        try:
            res = requests.post(f"http://127.0.0.1:5000/api/{algo}/sign", json={"message": txt_info.toPlainText()})
            if res.status_code == 200:
                txt_sign.setText(res.json()["signature"])
                QMessageBox.information(self, "Info", f"{algo.upper()} Signed Successfully")
        except Exception as e:
            print("Error:", e)

    def verify_msg(self, algo, txt_info, txt_sign):
        try:
            res = requests.post(f"http://127.0.0.1:5000/api/{algo}/verify", json={"message": txt_info.toPlainText(), "signature": txt_sign.toPlainText()})
            if res.status_code == 200:
                msg = "Verified Successfully" if res.json()["is_verified"] else "Verified Fail"
                QMessageBox.information(self, "Info", f"{algo.upper()}: {msg}")
        except Exception as e:
            print("Error:", e)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
