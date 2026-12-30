from flask import Flask, request, jsonify
import pymysql

app = Flask(__name__)

def db():
    return pymysql.connect(host='127.0.0.1', user='ops',
                           password='YOUR_DB_PASSWORD', database='dcim',
                           charset='utf8mb4')

@app.route('/api/env', methods=['POST'])
def report():
    d = request.get_json()
    conn = db()
    cur = conn.cursor()
    cur.execute("INSERT INTO env_data(device,temp,humidity) VALUES(%s,%s,%s)",
                (d['device'], d['temp'], d['humidity']))
    conn.commit()
    conn.close()
    return jsonify(status='ok')

@app.route('/api/env', methods=['GET'])
def latest():
    conn = db()
    cur = conn.cursor()
    cur.execute("SELECT device,temp,humidity,created_at FROM env_data ORDER BY id DESC LIMIT 20")
    rows = cur.fetchall()
    conn.close()
    return jsonify(rows)

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
