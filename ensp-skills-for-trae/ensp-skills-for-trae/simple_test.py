# -*- coding: utf-8 -*-
"""
简单测试：直接连接 AR1 并尝试配置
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
    data = sock.recv(1024)
    print(f"初始响应: {data.decode('gbk', errors='ignore')}")
except socket.timeout:
    pass

print("\n发送 quit 命令...")
for _ in range(2):
    sock.sendall(b'quit\n')
    time.sleep(0.3)
    try:
        data = sock.recv(1024)
        print(f"响应: {data.decode('gbk', errors='ignore')}")
    except socket.timeout:
        pass

print("\n发送 system-view 命令...")
sock.sendall(b'system-view\n')
time.sleep(1)
try:
    data = sock.recv(4096)
    print(f"响应: {data.decode('gbk', errors='ignore')}")
except socket.timeout:
    pass

print("\n发送 undo ospf 1 命令...")
sock.sendall(b'undo ospf 1\n')
time.sleep(2)
try:
    data = sock.recv(4096)
    print(f"响应: {data.decode('gbk', errors='ignore')}")
except socket.timeout:
    pass

print("\n发送 ip route-static 2.2.2.2 255.255.255.255 10.1.12.2 命令...")
sock.sendall(b'ip route-static 2.2.2.2 255.255.255.255 10.1.12.2\n')
time.sleep(2)
try:
    data = sock.recv(4096)
    print(f"响应: {data.decode('gbk', errors='ignore')}")
except socket.timeout:
    pass

print("\n发送 quit 命令...")
sock.sendall(b'quit\n')
time.sleep(0.5)

print("\n发送 save 命令...")
sock.sendall(b'save\n')
time.sleep(1)

print("\n发送 y 命令...")
sock.sendall(b'y\n')
time.sleep(2)

try:
    data = sock.recv(4096)
    print(f"响应: {data.decode('gbk', errors='ignore')}")
except socket.timeout:
    pass

print("\n发送 display ip routing-table 命令...")
sock.sendall(b'display ip routing-table\n')
time.sleep(3)

output = ""
sock.setblocking(False)
try:
    while True:
        data = sock.recv(8192)
        if not data:
            break
        output += data.decode('gbk', errors='ignore')
except BlockingIOError:
    pass
finally:
    sock.setblocking(True)
    sock.settimeout(10)

print("\n路由表内容:")
print(output)

sock.close()
