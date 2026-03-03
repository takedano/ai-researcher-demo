import os
from dotenv import load_dotenv
from ddgs import DDGS

# .env ファイルから環境変数を読み込む（Gemini API Keyなどを後で使うため）
load_dotenv()

def search_web(query: str, max_results: int = 3) -> str:
    """
    DuckDuckGoを使ってウェブ検索を行うツール関数です。
    AIエージェントに「この関数を使って最新情報を調べて」と教えるために使います。
    
    Args:
        query (str): 検索したいキーワード
        max_results (int): 取得する検索結果の上限数
        
    Returns:
        str: 検索結果のリスト（タイトル、URL、概要）をまとめたテキスト
    """
    try:
        # timelimit="y" を指定することで、過去1年以内の新しい情報を優先的に取得させます
        results = DDGS().text(query, max_results=max_results, timelimit="y")
        
        if not results:
            return f"「{query}」に関する検索結果は見つかりませんでした。"
            
        formatted_results = []
        for i, res in enumerate(results, 1):
            title = res.get('title', 'タイトルなし')
            href = res.get('href', '')
            body = res.get('body', '')
            
            formatted_results.append(f"{i}. タイトル: {title}\n   URL: {href}\n   概要: {body}\n")
            
        return "\n".join(formatted_results)
        
    except Exception as e:
        return f"検索中にエラーが発生しました: {e}"

# お試し実行用（このファイルを直接実行した時だけ動く）
if __name__ == "__main__":
    import sys
    # Windowsで絵文字や特殊文字をprintする時のエラーを防ぐおまじない
    sys.stdout.reconfigure(encoding='utf-8')
    
    test_query = "Next.js 14 新機能"
    print(f"「{test_query}」で検索テストを実行中...\n")
    print(search_web(test_query))
