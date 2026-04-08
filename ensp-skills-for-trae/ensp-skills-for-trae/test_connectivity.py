# -*- coding: utf-8 -*-
"""
测试连接到 eNSP 设备
"""
import socket
import time
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def test_device(host, port, timeout=3):
    """测试设备连通性"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        start_time = time.time()
        sock.connect((host, port))
        elapsed_ms = int((time.time() - start_time) * 1000)
        
        sock.sendall(b'\n')
        time.sleep(0.5)
        
        try:
            sock.recv(1024)
        except socket.timeout:
            pass
        
        sock.close()
        return True, elapsed_ms, None
    except ConnectionRefusedError:
        return False, 0, "连接被拒绝 - 设备可能未启动"
    except socket.timeout:
        return False, 0, "连接超时"
    except Exception as e:
        return False, 0, str(e)


if __name__ == "__main__":
    HOST = "127.0.0.1"
    devices = [
        ("AR1", 2000),
        ("AR2", 2001),
        ("AR3", 2002),
        ("AR4", 2003),
    ]
    
    print("# 连通性测试结果\n")
    print("| 设备 | 端口 | 状态 | 响应时间 |")
    print("|------|------|------|----------|")
    
    success_count = 0
    failed_count = 0
    
    for name, port in devices:
        ok, elapsed, error = test_device(HOST, port)
        if ok:
            status = "✓ OK"
            success_count += 1
            print(f"| {name} | {port} | {status} | {elapsed}ms |")
        else:
            status = f"✗ {error}"
            failed_count += 1
            print(f"| {name} | {port} | {status} | - |")
    
    print(f"\n**成功**: {success_count} / **失败**: {failed_count}")
