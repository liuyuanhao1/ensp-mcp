# -*- coding: utf-8 -*-
"""
重试 ping 测试
"""
import socket
import time
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def test_ping(source_port, target_ip):
    """从源设备 ping 目标 IP"""
    print(f"\n{'='*50}")
    print(f"测试连通性: 从端口 {source_port} ping {target_ip}")
    print(f"{'='*50}")
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(15)
        sock.connect(("127.0.0.1", source_port))
        
        time.sleep(1)
        sock.sendall(b'\n')
        time.sleep(0.5)
        
        for _ in range(2):
            sock.sendall(b'quit\n')
            time.sleep(0.3)
        
        print(f"发送 ping {target_ip}...")
        sock.sendall(f'ping {target_ip}\n'.encode('ascii'))
        time.sleep(8)
        
        try:
            output = sock.recv(8192)
            decoded = output.decode('gbk', errors='ignore')
            print(f"\nPing 结果:\n{decoded}")
            
            if "Reply" in decoded or "!" in decoded or "成功" in decoded:
                print("\n[OK] Ping 成功!")
                return True
            else:
                print("\n[WARN] Ping 可能失败")
                return False
        except socket.timeout:
            print("[FAIL] 等待响应超时")
            return False
        finally:
            sock.close()
            
    except Exception as e:
        print(f"[FAIL] Ping 测试失败: {e}")
        return False


def main():
    print("="*60)
    print("等待路由表收敛 (10秒)...")
    print("="*60)
    time.sleep(10)
    
    print("="*60)
    print("重新测试连通性")
    print("="*60)
    
    ping1_ok = test_ping(2000, "4.4.4.4")
    ping2_ok = test_ping(2003, "1.1.1.1")
    
    print(f"\n{'='*60}")
    print("测试结果")
    print(f"{'='*60}")
    print(f"AR1 -> AR4 Ping: {'✓ 成功' if ping1_ok else '✗ 失败'}")
    print(f"AR4 -> AR1 Ping: {'✓ 成功' if ping2_ok else '✗ 失败'}")


if __name__ == "__main__":
    main()
