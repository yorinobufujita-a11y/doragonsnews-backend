import schedule
import time
import requests
import threading
from datetime import datetime

class NewsScheduler:
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
        self.running = False
        self.thread = None
    
    def update_news(self):
        """ニュースを更新"""
        try:
            response = requests.post(f"{self.base_url}/api/news/auto-update")
            if response.status_code == 200:
                data = response.json()
                print(f"[{datetime.now()}] ニュース更新: {data.get('message', 'Success')}")
            else:
                print(f"[{datetime.now()}] ニュース更新エラー: {response.status_code}")
        except Exception as e:
            print(f"[{datetime.now()}] ニュース更新エラー: {e}")
    
    def run_scheduler(self):
        """スケジューラーを実行"""
        print(f"[{datetime.now()}] ニュース自動更新スケジューラーを開始しました")
        
        # 1時間ごとにニュースを更新
        schedule.every().hour.do(self.update_news)
        
        # 初回実行
        self.update_news()
        
        while self.running:
            schedule.run_pending()
            time.sleep(60)  # 1分ごとにチェック
    
    def start(self):
        """スケジューラーを開始"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self.run_scheduler, daemon=True)
            self.thread.start()
            print("ニュース自動更新スケジューラーが開始されました")
    
    def stop(self):
        """スケジューラーを停止"""
        self.running = False
        if self.thread:
            self.thread.join()
        print("ニュース自動更新スケジューラーが停止されました")

# スケジューラーのインスタンス
news_scheduler = NewsScheduler()

if __name__ == "__main__":
    # スタンドアロンでスケジューラーを実行
    news_scheduler.running = True
    news_scheduler.run_scheduler()

