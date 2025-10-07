from flask import Flask, jsonify
import socket

app = Flask(__name__)

@app.route('/')
def home():
    return """
    <h1>NavPath Test Server</h1>
    <p>If you can see this, your server is running!</p>
    <p>Try the <a href="/mobile">mobile interface</a></p>
    """

@app.route('/mobile')
def mobile():
    return """
    <h1>NavPath Mobile</h1>
    <p>Mobile interface is working!</p>
    """

@app.route('/api/test')
def api_test():
    return jsonify({"status": "success", "message": "API is working"})

def get_ip_address():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except:
        return "127.0.0.1"

if __name__ == '__main__':
    ip = get_ip_address()
    print("🚀 Server Starting...")
    print(f"📍 Local: http://127.0.0.1:5000")
    print(f"📱 Mobile: http://{ip}:5000")
    print(f"📱 Mobile Interface: http://{ip}:5000/mobile")
    print("=" * 50)
    
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)