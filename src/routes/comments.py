from flask import Blueprint, request, jsonify
import json
import os
from datetime import datetime

comments_bp = Blueprint('comments', __name__)

# コメントデータファイルのパス
COMMENTS_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'comments.json')

def load_comments():
    """コメントデータを読み込む"""
    if os.path.exists(COMMENTS_FILE):
        with open(COMMENTS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_comments(comments):
    """コメントデータを保存する"""
    os.makedirs(os.path.dirname(COMMENTS_FILE), exist_ok=True)
    with open(COMMENTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(comments, f, ensure_ascii=False, indent=2)

@comments_bp.route('/comments/<article_id>', methods=['GET'])
def get_comments(article_id):
    """指定された記事のコメントを取得"""
    try:
        comments = load_comments()
        article_comments = comments.get(article_id, [])
        return jsonify({
            'success': True,
            'comments': article_comments
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@comments_bp.route('/comments/<article_id>', methods=['POST'])
def add_comment(article_id):
    """新しいコメントを追加"""
    try:
        data = request.get_json()
        
        if not data or not data.get('name') or not data.get('comment'):
            return jsonify({
                'success': False,
                'error': '名前とコメントは必須です'
            }), 400
        
        comments = load_comments()
        
        if article_id not in comments:
            comments[article_id] = []
        
        # 新しいコメントを作成
        new_comment = {
            'id': len(comments[article_id]) + 1,
            'name': data['name'],
            'comment': data['comment'],
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'good': 0,
            'bad': 0
        }
        
        comments[article_id].append(new_comment)
        save_comments(comments)
        
        return jsonify({
            'success': True,
            'comment': new_comment
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@comments_bp.route('/comments/<article_id>/<int:comment_id>/vote', methods=['POST'])
def vote_comment(article_id, comment_id):
    """コメントに評価を追加（Good/Bad）"""
    try:
        data = request.get_json()
        vote_type = data.get('type')  # 'good' or 'bad'
        
        if vote_type not in ['good', 'bad']:
            return jsonify({
                'success': False,
                'error': '無効な評価タイプです'
            }), 400
        
        comments = load_comments()
        
        if article_id not in comments:
            return jsonify({
                'success': False,
                'error': '記事が見つかりません'
            }), 404
        
        # 指定されたコメントを見つける
        comment_found = False
        for comment in comments[article_id]:
            if comment['id'] == comment_id:
                comment[vote_type] += 1
                comment_found = True
                break
        
        if not comment_found:
            return jsonify({
                'success': False,
                'error': 'コメントが見つかりません'
            }), 404
        
        save_comments(comments)
        
        return jsonify({
            'success': True,
            'message': f'{vote_type}評価を追加しました'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@comments_bp.route('/comments/count/<article_id>', methods=['GET'])
def get_comment_count(article_id):
    """指定された記事のコメント数を取得"""
    try:
        comments = load_comments()
        count = len(comments.get(article_id, []))
        return jsonify({
            'success': True,
            'count': count
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

