# -*- coding: utf-8 -*-
"""
简单查看设备信息：接口 IP 和路由表
"""
import socket
import time
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def get_info(port, device_name):
    """获取设备信息"""
    print(f"\n{'='*60}")
    print(f"{device_name} (端口 {port}) 信息")
    print(f"{'='*60}")
    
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
        
        print("\n--- 接口 IP 信息 ---")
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
        
        print(output)
        
        print("\n--- 路由表 ---")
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
        
        print(output)
        
        sock.close()
        
    except Exception as e:
        print(f"[FAIL] 获取信息失败: {e}")


def main():
    print("="*60)
    print("查看所有设备当前配置")
    print("="*60)
    
    devices = [
        ("AR1", 2000),
        ("AR2", 2001),
        ("AR3", 2002),
        ("AR4", 2003),
    ]
    
    for name, port in devices:
        get_info(port, name)


if __name__ == "__main__":
    main()
