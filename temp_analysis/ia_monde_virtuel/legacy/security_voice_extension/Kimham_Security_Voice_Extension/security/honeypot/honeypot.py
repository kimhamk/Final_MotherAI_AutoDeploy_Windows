
from flask import Flask, request
import logging
app=Flask(__name__)
logging.basicConfig(filename='honeypot.log', level=logging.INFO)

@app.route('/login', methods=['POST'])
def fake_login():
    ip=request.remote_addr
    logging.info(f'Honeypot caught login attempt from {ip}')
    # simulate delay and response
    return "Invalid credentials", 401

@app.route('/')
def index():
    return "Welcome to service"

if __name__=='__main__':
    app.run(port=7200)
