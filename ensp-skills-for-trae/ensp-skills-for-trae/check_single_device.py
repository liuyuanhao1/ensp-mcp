# -*- coding: utf-8 -*-
"""
查看单个设备配置
"""
import socket
import time

port = 2000
device_name = "AR1"

print(f"连接 {device_name} (端口 {port})...")

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.settimeout(10)
sock.connect(("127.0.0.1", port))

time.sleep(1)
sock.sendall(b'\n')
time.sleep(0.5)

try:
    sock.recv(1024)
except socket.timeout:
    pass

for _ in range(2):
    sock.sendall(b'quit\n')
    time.sleep(0.3)
    try:
        sock.recv(1024)
    except socket.timeout:
        pass

print("发送: display ip interface brief")
sock.sendall(b'display ip interface brief\n')
time.sleep(2)

output = ""
sock.setblocking(False)
try:
    while True:
        data = sock.recv(4096)
        if not data:
            break
        output += data.decode('gbk', errors='ignore')
except BlockingIOError:
    pass
finally:
    sock.setblocking(True)
    sock.settimeout(10)

print("\n接口 IP 信息:")
print(output)

print("\n发送: display ospf brief")
sock.sendall(b'display ospf brief\n')
time.sleep(2)

output = ""
sock.setblocking(False)
try:
    while True:
        data = sock.recv(4096)
        if not data:
            break
        output += data.decode('gbk', errors='ignore')
except BlockingIOError:
    pass
finally:
    sock.setblocking(True)
    sock.settimeout(10)

print("\nOSPF 信息:")
print(output)

sock.close()
