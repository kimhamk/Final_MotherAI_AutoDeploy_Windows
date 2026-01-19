
import pyotp
import qrcode
import io
from flask import Flask, request, jsonify, send_file
app = Flask(__name__)
# In real use store secret per admin in DB or secure store
SECRET = pyotp.random_base32()

@app.route('/setup')
def setup():
    uri = pyotp.totp.TOTP(SECRET).provisioning_uri(name='admin@kimham.local', issuer_name='MotherAI')
    # generate QR
    img = qrcode.make(uri)
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return send_file(buf, mimetype='image/png')

@app.route('/verify', methods=['POST'])
def verify():
    code = request.json.get('code')
    totp = pyotp.TOTP(SECRET)
    ok = totp.verify(code)
    return jsonify({'valid': ok})

if __name__=='__main__':
    app.run(port=7100)
