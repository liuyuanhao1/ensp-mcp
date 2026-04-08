# -*- coding: utf-8 -*-
"""
检查所有设备的路由表
"""
import socket
import time
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def check_routing_table(port, device_name):
    """检查路由表"""
    print(f"\n{'='*50}")
    print(f"检查 {device_name} 路由表")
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
        
        print("执行: display ip routing-table")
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
        
        sock.close()
        
        print("\n路由表内容:")
        print(output)
        
        return True
        
    except Exception as e:
        print(f"[FAIL] 检查路由表失败: {e}")
        return False


def main():
    print("="*60)
    print("检查所有设备路由表")
    print("="*60)
    
    devices = [
        ("AR1", 2000),
        ("AR2", 2001),
        ("AR3", 2002),
        ("AR4", 2003),
    ]
    
    for name, port in devices:
        check_routing_table(port, name)


if __name__ == "__main__":
    main()
