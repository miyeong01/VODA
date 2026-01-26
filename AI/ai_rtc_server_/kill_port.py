import psutil
import sys

def kill_process_on_port(port):
    """특정 포트를 사용하는 모든 프로세스 종료"""
    killed = []
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            for conn in proc.connections():
                if conn.laddr.port == port:
                    print(f"Killing process {proc.pid} ({proc.name()}) using port {port}")
                    proc.kill()
                    killed.append(proc.pid)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return killed

if __name__ == "__main__":
    port = 8000
    killed = kill_process_on_port(port)
    if killed:
        print(f"Killed {len(killed)} processes: {killed}")
    else:
        print(f"No processes found using port {port}")
