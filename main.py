import subprocess
import sys
import threading
import time
from datetime import datetime
from queue import Queue

# Tự động cài requests nếu chưa có
try:
    import requests
except ImportError:
    print("📦 Đang cài đặt requests...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
    import requests

class AFKRunning:
    def __init__(self, api_key, stt):
        self.api_key = api_key
        self.stt = stt
        self.running = True
        self.count = 0
        self.total_credits = 0
        self.base_url = "https://dash.lemonhost.me/api/user/billingafk"
        self.headers = {
            "accept": "application/json, text/plain, */*",
            "content-type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "user-agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36"
        }
    
    def send_afk(self):
        try:
            res = requests.post(f"{self.base_url}/work", headers=self.headers, 
                              json={"minutes_afk": 1}, timeout=10)
            return res.json() if res.ok else None
        except:
            return None
    
    def run(self):
        while self.running:
            try:
                result = self.send_afk()
                
                if result and result.get('success'):
                    self.count += 1
                    data = result.get('data', {})
                    credits = data.get('credits_awarded', 0)
                    self.total_credits += credits
                    
                    now = datetime.now().strftime("%H:%M:%S")
                    print(f"\n[{now}] [TK{self.stt}] ✅ Lần {self.count} | +{credits} | Tổng: {self.total_credits}")
                    print("📝 Nhập 'add' để thêm API key mới: ", end='', flush=True)
                
                # Đợi 60 giây
                for _ in range(60):
                    if not self.running:
                        break
                    time.sleep(1)
                    
            except:
                time.sleep(5)
    
    def stop(self):
        self.running = False
        print(f"\n🛑 [TK{self.stt}] Đã dừng - Tổng credits: {self.total_credits}")

def input_listener(accounts, next_stt):
    """Thread lắng nghe lệnh add từ bàn phím"""
    while True:
        cmd = input().strip().lower()
        if cmd == 'add':
            api_key = input("🔑 Nhập API key mới: ").strip()
            if api_key:
                stt = next_stt[0]
                next_stt[0] += 1
                
                afk = AFKRunning(api_key, stt)
                thread = threading.Thread(target=afk.run, daemon=True)
                thread.start()
                
                accounts.append((afk, thread))
                print(f"✅ Đã thêm TK{stt} vào lúc {datetime.now().strftime('%H:%M:%S')}")
            print("📝 Nhập 'add' để thêm API key mới: ", end='', flush=True)

def main():
    print("🚀 TOOL AFK LEMON - THÊM API KHI ĐANG CHẠY")
    print("📝 Nhập API key ban đầu, gõ 'done' để bắt đầu")
    print("💡 Trong khi chạy, gõ 'add' để thêm API key mới\n")
    
    # Nhập API key ban đầu
    api_keys = []
    stt = 1
    
    while True:
        key = input(f"🔑 API key thứ {stt}: ").strip()
        
        if key.lower() == 'done':
            if not api_keys:
                print("❌ Chưa có API key nào! Thoát chương trình.")
                return
            break
            
        if key:
            api_keys.append(key)
            stt += 1
            print(f"✅ Đã thêm API key thứ {len(api_keys)}")
        else:
            print("❌ API key không được để trống!")
    
    print(f"\n🎉 BẮT ĐẦU CHẠY {len(api_keys)} TÀI KHOẢN")
    print("🛑 Nhấn Ctrl+C để dừng tất cả\n")
    
    accounts = []
    next_stt = [len(api_keys) + 1]
    
    # Khởi chạy các tài khoản ban đầu
    for i, api_key in enumerate(api_keys, 1):
        afk = AFKRunning(api_key, i)
        thread = threading.Thread(target=afk.run, daemon=True)
        thread.start()
        accounts.append((afk, thread))
        time.sleep(0.5)
    
    # Thread lắng nghe lệnh add
    print("📝 Nhập 'add' để thêm API key mới: ", end='', flush=True)
    listener = threading.Thread(target=input_listener, args=(accounts, next_stt), daemon=True)
    listener.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n⛔ Đang dừng tất cả tài khoản...")
        for afk, _ in accounts:
            afk.stop()
        print("✅ Đã dừng hoàn toàn!")
        time.sleep(2)

if __name__ == "__main__":
    main()
