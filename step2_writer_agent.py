import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Step 1で作った検索関数を読み込む
from step1_search_tool import search_web

# 環境変数の読み込み (.env から GEMINI_API_KEY を取得)
load_dotenv(encoding="utf-8")

# Gemini クライアントの初期化
# （環境変数 GEMINI_API_KEY が自動で使われます）
# APIキーは別途設定してください： os.environ["GEMINI_API_KEY"] = "your_api_key_here"
client = genai.Client()

from datetime import datetime

def determine_persona(topic: str) -> str:
    """
    ユーザーの入力テーマから、最も適切な専門家のロール（肩書き）を決定する「ルーターAI」。
    """
    router_prompt = """
    あなたはテーマを分析し、最適な回答ができる「専門家の肩書き」を決定するAIです。
    ユーザーの入力テーマについて、最もふさわしい専門家の肩書き（例：政治経済アナリスト、歴史学者、心理カウンセラーなど）を1つだけ、簡潔に回答してください。
    余計な説明や挨拶は一切不要です。肩書きの単語（名詞）のみを出力してください。
    """
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"テーマ: {topic}",
            config=types.GenerateContentConfig(
                system_instruction=router_prompt,
                temperature=0.2, # ばらつきを抑える
            )
        )
        return response.text.strip()
    except Exception as e:
        return "IT・テクニカルライター" # エラー時はデフォルト

def run_writer_agent(topic: str, persona: str = "IT・テクニカルライター") -> str:
    """
    検索ツールを使って、指定されたテーマのレポートを作成するライターエージェント。
    """
    
    current_date = datetime.now().strftime("%Y年%m月%d日")
    
    # 🌟 エージェントへの指示書を動的に作成（ペルソナを埋め込む）
    WRITER_PROMPT = f"""
    あなたは優秀な【{persona}】として振る舞ってください。専門家としての知見を活かして解説してください。
    今日の日付は【{current_date}】です。これを基準に「最新」を判断してください。
    ユーザーから与えられたテーマについて、必ず **検索ツール(search_web)** を使用して最新情報を集め、
    以下の要件を満たす分かりやすいレポート（Markdown形式）を作成してください。

    【要件】
    1. 構成: タイトル、概要、見出しを用いた詳細解説、まとめの構成にする。
    2. 客観性: 事実にはできるだけ具体的な数字（リリース月、バージョン番号など）を含める。
    3. 自立性: 自分の知識だけで回答せず、必ず検索ツールで裏付け情報を取得してから執筆する。
    """

    print(f"📝 ライターエージェントが「{topic}」について執筆を開始します... (検索中...)")
    
    try:
        # 🤖 Gemini の呼び出し設定
        response = client.models.generate_content(
            model='gemini-2.5-flash', # 高速でコストパフォーマンスに優れたモデル
            contents=f"以下のテーマについて詳細なレポートを作成してください。\nテーマ: {topic}",
            config=types.GenerateContentConfig(
                system_instruction=WRITER_PROMPT,
                tools=[search_web], # 🛠️ ここで検索ツールを持たせます！
                temperature=0.7, # 少しだけ創造性を持たせる
            )
        )
        
        return response.text
        
    except Exception as e:
        return f"執筆中にエラーが発生しました: {e}\n(APIキーが設定されていない可能性があります。)"

# お試し実行用
if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    
    # 実行前にAPIキーの確認
    if not os.environ.get("GEMINI_API_KEY"):
        print("⚠️ エラー: GEMINI_API_KEY が設定されていません。")
        print(".env ファイルを作成するか、環境変数に設定してください。")
        exit(1)
        
    test_topic = "少子化対策に必要な最新のアプローチ"
    print("ルーターAIを起動して専門家を決定します...")
    persona = determine_persona(test_topic)
    print(f"👉 選ばれた専門家: {persona}")
    
    report = run_writer_agent(test_topic, persona)
    
    print("\n" + "="*50)
    print("✨ ライターエージェントの作成したレポート")
    print("="*50 + "\n")
    print(report)
