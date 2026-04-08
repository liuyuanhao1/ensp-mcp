# -*- coding: utf-8 -*-
"""
简单查看设备配置
"""
import socket
import time
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def view_device(port, name):
    print(f"\n{'='*50}")
    print(f"{name} (端口 {port})")
    print(f"{'='*50}")
    
    try:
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
        
        sock.sendall(b'display current-configuration\n')
        time.sleep(4)
        
        output = ""
        sock.setblocking(False)
        try:
            while True:
                data = sock.recv(16384)
                if not data:
                    break
                output += data.decode('gbk', errors='ignore')
        except BlockingIOError:
            pass
        finally:
            sock.setblocking(True)
            sock.settimeout(10)
        
        sock.close()
        
        print(output)
        return output
        
    except Exception as e:
        print(f"错误: {e}")
        return None


def main():
    devices = [("AR1", 2000), ("AR2", 2001), ("AR3", 2002), ("AR4", 2003)]
    
    for name, port in devices:
        view_device(port, name)


if __name__ == "__main__":
    main()
