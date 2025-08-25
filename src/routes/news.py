import requests
import json
import os
from datetime import datetime, timedelta
from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

news_bp = Blueprint('news', __name__)

# NewsAPIの設定（実際の使用時はAPIキーを設定）
NEWS_API_KEY = "YOUR_NEWS_API_KEY"  # 実際のAPIキーに置き換える
NEWS_API_BASE_URL = "https://newsapi.org/v2/everything"

# ニュースデータを保存するJSONファイルのパス
NEWS_DATA_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'news_data.json')

def ensure_data_directory():
    """データディレクトリが存在することを確認"""
    data_dir = os.path.dirname(NEWS_DATA_FILE)
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)

def load_news_data():
    """保存されたニュースデータを読み込み"""
    ensure_data_directory()
    if os.path.exists(NEWS_DATA_FILE):
        try:
            with open(NEWS_DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {"articles": [], "last_updated": None}
    return {"articles": [], "last_updated": None}

def save_news_data(data):
    """ニュースデータを保存"""
    ensure_data_directory()
    with open(NEWS_DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def fetch_dragons_news():
    """ドラゴンズ関連のニュースを取得"""
    try:
        # ドラゴンズ関連のキーワード
        keywords = [
            "中日ドラゴンズ",
            "ドラゴンズ",
            "中日",
            "バンテリンドーム",
            "ナゴヤドーム"
        ]
        
        all_articles = []
        
        # 各キーワードでニュースを検索
        for keyword in keywords:
            params = {
                "q": keyword,
                "language": "ja",
                "sortBy": "publishedAt",
                "pageSize": 10,
                "apiKey": NEWS_API_KEY
            }
            
            # NewsAPIが利用できない場合のダミーデータ
            if NEWS_API_KEY == "YOUR_NEWS_API_KEY":
                # ダミーニュースデータを生成
                dummy_articles = generate_dummy_news(keyword)
                all_articles.extend(dummy_articles)
            else:
                response = requests.get(NEWS_API_BASE_URL, params=params)
                if response.status_code == 200:
                    data = response.json()
                    articles = data.get("articles", [])
                    all_articles.extend(articles)
        
        # 重複を除去し、日付順にソート
        unique_articles = []
        seen_urls = set()
        
        for article in all_articles:
            if article["url"] not in seen_urls:
                seen_urls.add(article["url"])
                unique_articles.append(article)
        
        # 日付順にソート（新しい順）
        unique_articles.sort(key=lambda x: x["publishedAt"], reverse=True)
        
        # 最大24記事に制限
        return unique_articles[:24]
        
    except Exception as e:
        print(f"ニュース取得エラー: {e}")
        return []

def generate_dummy_news(keyword):
    """ダミーニュースデータを生成"""
    current_time = datetime.now()
    dummy_articles = []
    
    news_templates = [
        {
            "title": f"{keyword}、新外国人選手獲得を発表",
            "description": f"{keyword}は本日、新たな外国人選手の獲得を正式に発表しました。来シーズンに向けて戦力強化を図ります。",
            "category": "移籍"
        },
        {
            "title": f"{keyword}春季キャンプ日程が決定",
            "description": f"2025年シーズンに向けた{keyword}の春季キャンプの日程が正式に決定されました。",
            "category": "キャンプ"
        },
        {
            "title": f"{keyword}ファン感謝デー開催決定",
            "description": f"今年も{keyword}のファン感謝デーの開催が決定しました。選手との交流イベントなど盛りだくさんの内容をお届けします。",
            "category": "イベント"
        },
        {
            "title": f"{keyword}若手選手の成長に期待",
            "description": f"昨シーズン活躍した{keyword}の若手選手たちの更なる成長に期待が高まっています。",
            "category": "選手"
        }
    ]
    
    for i, template in enumerate(news_templates):
        article_time = current_time - timedelta(hours=i)
        article = {
            "source": {"id": "dragons-news", "name": "ドラゴンズニュース"},
            "author": "ドラゴンズ記者",
            "title": template["title"],
            "description": template["description"],
            "url": f"https://example.com/news/{keyword.lower()}-{i+1}",
            "urlToImage": "https://via.placeholder.com/400x200",
            "publishedAt": article_time.isoformat() + "Z",
            "content": template["description"] + " 詳細は公式サイトをご確認ください。",
            "category": template["category"]
        }
        dummy_articles.append(article)
    
    return dummy_articles

@news_bp.route('/news', methods=['GET'])
@cross_origin()
def get_news():
    """ニュース一覧を取得"""
    try:
        data = load_news_data()
        return jsonify({
            "status": "success",
            "articles": data["articles"],
            "last_updated": data["last_updated"],
            "total": len(data["articles"])
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@news_bp.route('/news/refresh', methods=['POST'])
@cross_origin()
def refresh_news():
    """ニュースを手動で更新"""
    try:
        articles = fetch_dragons_news()
        data = {
            "articles": articles,
            "last_updated": datetime.now().isoformat()
        }
        save_news_data(data)
        
        return jsonify({
            "status": "success",
            "message": "ニュースが更新されました",
            "articles": articles,
            "total": len(articles)
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@news_bp.route('/news/auto-update', methods=['POST'])
@cross_origin()
def auto_update_news():
    """自動更新を実行（スケジューラー用）"""
    try:
        data = load_news_data()
        last_updated = data.get("last_updated")
        
        # 1時間以上経過している場合のみ更新
        if last_updated:
            last_update_time = datetime.fromisoformat(last_updated.replace('Z', ''))
            if datetime.now() - last_update_time < timedelta(hours=1):
                return jsonify({
                    "status": "skipped",
                    "message": "まだ更新時間ではありません"
                })
        
        articles = fetch_dragons_news()
        new_data = {
            "articles": articles,
            "last_updated": datetime.now().isoformat()
        }
        save_news_data(new_data)
        
        return jsonify({
            "status": "success",
            "message": "ニュースが自動更新されました",
            "total": len(articles)
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

