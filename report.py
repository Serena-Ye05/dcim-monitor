import time, random, urllib.request, json

url = 'http://127.0.0.1/api/env'
devices = ['A01-rack', 'A02-rack', 'B01-rack', 'C01-rack']

while True:
    d = {
        'device': random.choice(devices),
        'temp': round(random.uniform(20, 30), 2),
        'humidity': round(random.uniform(40, 70), 2)
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(d).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            print(resp.read().decode(), d, flush=True)
    except Exception as e:
        print('error:', e, flush=True)
    time.sleep(3)
