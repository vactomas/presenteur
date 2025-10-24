import json
import socket

sock = socket.socket()
sock.connect(("127.0.0.1", 24680))

payload = {'command': 'toggle_overlay'}

sock.send(json.dumps(payload).encode('utf-8'))

data = sock.recv(4096).decode('utf-8')
print(f"Incomming data: {json.loads(data)}")

sock.close()
