from flask import Flask, request, jsonify
from cipher.rsa import RSACipher
from cipher.ecc import ECCCipher
import math

app = Flask(__name__)

rsa_cipher = RSACipher()
ecc_cipher = ECCCipher()

# --- RSA API ---
@app.route('/api/rsa/generate_keys', methods=['GET'])
def rsa_generate_keys():
    rsa_cipher.generate_keys()
    return jsonify({'message': 'Keys generated successfully'})

@app.route('/api/rsa/encrypt', methods=['POST'])
def rsa_encrypt():
    data = request.json
    message = data['message']
    key_type = data['key_type']
    private_key, public_key = rsa_cipher.load_keys()
    key = public_key if key_type == 'public' else private_key
    encrypted_message = rsa_cipher.encrypt(message, key)
    return jsonify({'encrypted_message': encrypted_message.hex()})

@app.route('/api/rsa/decrypt', methods=['POST'])
def rsa_decrypt():
    data = request.json
    ciphertext = bytes.fromhex(data['ciphertext'])
    key_type = data['key_type']
    private_key, public_key = rsa_cipher.load_keys()
    key = public_key if key_type == 'public' else private_key
    decrypted_message = rsa_cipher.decrypt(ciphertext, key)
    return jsonify({'decrypted_message': decrypted_message})

@app.route('/api/rsa/sign', methods=['POST'])
def rsa_sign_message():
    data = request.json
    private_key, _ = rsa_cipher.load_keys()
    signature = rsa_cipher.sign(data['message'], private_key)
    return jsonify({'signature': signature.hex()})

@app.route('/api/rsa/verify', methods=['POST'])
def rsa_verify_signature():
    data = request.json
    _, public_key = rsa_cipher.load_keys()
    signature = bytes.fromhex(data['signature'])
    is_verified = rsa_cipher.verify(data['message'], signature, public_key)
    return jsonify({'is_verified': is_verified})

# --- ECC API ---
@app.route('/api/ecc/generate_keys', methods=['GET'])
def ecc_generate_keys():
    ecc_cipher.generate_keys()
    return jsonify({'message': 'Keys generated successfully'})

@app.route('/api/ecc/sign', methods=['POST'])
def ecc_sign_message():
    data = request.json
    private_key, _ = ecc_cipher.load_keys()
    signature = ecc_cipher.sign(data['message'], private_key)
    return jsonify({'signature': signature.hex()})

@app.route('/api/ecc/verify', methods=['POST'])
def ecc_verify_signature():
    data = request.json
    _, public_key = ecc_cipher.load_keys()
    signature = bytes.fromhex(data['signature'])
    is_verified = ecc_cipher.verify(data['message'], signature, public_key)
    return jsonify({'is_verified': is_verified})

# --- CLASSICAL CIPHERS API ---
@app.route('/api/caesar/encrypt', methods=['POST'])
def caesar_encrypt():
    data = request.json
    text, key = data['plain_text'], int(data['key'])
    res = "".join(chr((ord(c) - (65 if c.isupper() else 97) + key) % 26 + (65 if c.isupper() else 97)) if c.isalpha() else c for c in text)
    return jsonify({'encrypted_message': res})

@app.route('/api/caesar/decrypt', methods=['POST'])
def caesar_decrypt():
    data = request.json
    text, key = data['cipher_text'], int(data['key'])
    res = "".join(chr((ord(c) - (65 if c.isupper() else 97) - key) % 26 + (65 if c.isupper() else 97)) if c.isalpha() else c for c in text)
    return jsonify({'decrypted_message': res})

@app.route('/api/vigenere/encrypt', methods=['POST'])
def vigenere_encrypt():
    data = request.json
    text, key = data['plain_text'], data['key'].upper()
    res, idx = [], 0
    for c in text:
        if c.isalpha():
            base = 65 if c.isupper() else 97
            shift = ord(key[idx % len(key)]) - 65
            res.append(chr((ord(c) - base + shift) % 26 + base))
            idx += 1
        else: res.append(c)
    return jsonify({'encrypted_message': "".join(res)})

@app.route('/api/vigenere/decrypt', methods=['POST'])
def vigenere_decrypt():
    data = request.json
    text, key = data['cipher_text'], data['key'].upper()
    res, idx = [], 0
    for c in text:
        if c.isalpha():
            base = 65 if c.isupper() else 97
            shift = ord(key[idx % len(key)]) - 65
            res.append(chr((ord(c) - base - shift) % 26 + base))
            idx += 1
        else: res.append(c)
    return jsonify({'decrypted_message': "".join(res)})

@app.route('/api/railfence/encrypt', methods=['POST'])
def railfence_encrypt():
    data = request.json
    text, rails = data['plain_text'], int(data['key'])
    fence = [[] for _ in range(rails)]
    rail, step = 0, 1
    for c in text:
        fence[rail].append(c)
        rail += step
        if rail == 0 or rail == rails - 1: step = -step
    return jsonify({'encrypted_message': "".join("".join(r) for r in fence)})

@app.route('/api/railfence/decrypt', methods=['POST'])
def railfence_decrypt():
    data = request.json
    text, rails = data['cipher_text'], int(data['key'])
    pattern = []
    rail, step = 0, 1
    for _ in text:
        pattern.append(rail)
        rail += step
        if rail == 0 or rail == rails - 1: step = -step
    idx = 0
    fence = [[] for _ in range(rails)]
    for r in range(rails):
        for p in pattern:
            if p == r:
                fence[r].append(text[idx])
                idx += 1
    res = [fence[p].pop(0) for p in pattern]
    return jsonify({'decrypted_message': "".join(res)})

@app.route('/api/transposition/encrypt', methods=['POST'])
def transposition_encrypt():
    data = request.json
    text, key = data['plain_text'], int(data['key'])
    res = [''] * key
    for col in range(key):
        ptr = col
        while ptr < len(text):
            res[col] += text[ptr]
            ptr += key
    return jsonify({'encrypted_message': ''.join(res)})

@app.route('/api/transposition/decrypt', methods=['POST'])
def transposition_decrypt():
    data = request.json
    text, key = data['cipher_text'], int(data['key'])
    cols = math.ceil(len(text) / key)
    rows = key
    shaded = (cols * rows) - len(text)
    res = [''] * cols
    col, row = 0, 0
    for c in text:
        res[col] += c
        col += 1
        if (col == cols) or (col == cols - 1 and row >= rows - shaded):
            col = 0
            row += 1
    return jsonify({'decrypted_message': ''.join(res)})

@app.route('/api/playfair/encrypt', methods=['POST'])
def playfair_encrypt():
    data = request.json
    key = "".join(dict.fromkeys(data['key'].upper().replace("J", "I") + "ABCDEFGHIKLMNOPQRSTUVWXYZ"))
    matrix = [list(key[i:i+5]) for i in range(0, 25, 5)]
    pos = {matrix[r][c]: (r, c) for r in range(5) for c in range(5)}
    text = "".join(c for c in data['plain_text'].upper().replace("J", "I") if c.isalpha())
    pairs, i = [], 0
    while i < len(text):
        a = text[i]
        b = text[i+1] if i+1 < len(text) else 'X'
        if a == b: pairs.append((a, 'X')); i += 1
        else: pairs.append((a, b)); i += 2
    res = ""
    for a, b in pairs:
        r1, c1 = pos[a]; r2, c2 = pos[b]
        if r1 == r2: res += matrix[r1][(c1+1)%5] + matrix[r2][(c2+1)%5]
        elif c1 == c2: res += matrix[(r1+1)%5][c1] + matrix[(r2+1)%5][c2]
        else: res += matrix[r1][c2] + matrix[r2][c1]
    return jsonify({'encrypted_message': res})

@app.route('/api/playfair/decrypt', methods=['POST'])
def playfair_decrypt():
    data = request.json
    key = "".join(dict.fromkeys(data['key'].upper().replace("J", "I") + "ABCDEFGHIKLMNOPQRSTUVWXYZ"))
    matrix = [list(key[i:i+5]) for i in range(0, 25, 5)]
    pos = {matrix[r][c]: (r, c) for r in range(5) for c in range(5)}
    text = data['cipher_text'].upper()
    res = ""
    for i in range(0, len(text), 2):
        r1, c1 = pos[text[i]]; r2, c2 = pos[text[i+1]]
        if r1 == r2: res += matrix[r1][(c1-1)%5] + matrix[r2][(c2-1)%5]
        elif c1 == c2: res += matrix[(r1-1)%5][c1] + matrix[(r2-1)%5][c2]
        else: res += matrix[r1][c2] + matrix[r2][c1]
    return jsonify({'decrypted_message': res})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
