import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from step1_search_tool import search_web

# 環境変数の読み込み
load_dotenv(encoding="utf-8")
client = genai.Client()

def run_checker_agent(draft_text: str) -> str:
    """
    ライターエージェントが書いた記事（第1稿）を受け取り、
    検索ツールを使ってファクトチェック（事実確認）を行うエージェント。
    """
    
    # 🕵️ チェッカー専用の厳しいプロンプト（指示書）
    CHECKER_PROMPT = """
    あなたは非常に厳格で優秀なファクトチェッカー（事実確認者）です。
    与えられた文章の中に含まれる「客観的な事実（数字、バージョン名、年号、固有名詞など）」を抽出し、
    必ず **検索ツール(search_web)** を使ってその真偽を一次情報（公式情報など）で確認してください。

    【出力フォーマット（Markdown形式）】
    ## 🔍 ファクトチェック結果まとめ
    （全体的な評価を短く記載）

    ## ⚠️ 修正が必要な箇所 / 補足が必要な箇所
    - **元の記述**: [レポート内の怪しい・または間違っている記述]
    - **検証結果**: [検索ツールで得られた事実]
    - **修正案**: [どのように直すべきか]
    
    （※もし全て完全に正しい場合は、「修正箇所なし。全て事実と確認できました。」と出力してください）
    """
    
    print("🕵️ チェッカーエージェントが記事の事実確認（ファクトチェック）を開始します... (検索・検証中...)")
    
    try:
        # 🤖 Gemini の呼び出し設定
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"以下の文章をファクトチェックしてください。\n\n【検証対象の文章】\n{draft_text}",
            config=types.GenerateContentConfig(
                system_instruction=CHECKER_PROMPT,
                tools=[search_web], # 🛠️ チェッカーにも同じ検索ツールを持たせます
                temperature=0.2, # 検証役なので、創造性（事実のブレ）を極力減らすため低めに設定
            )
        )
        
        return response.text
        
    except Exception as e:
        return f"ファクトチェック中にエラーが発生しました: {e}"

# お試し実行用（AIがわざと間違えた文章を渡してテストします）
if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    
    if not os.environ.get("GEMINI_API_KEY"):
        print("⚠️ エラー: GEMINI_API_KEY が設定されていません。")
        exit(1)
        
    # わざと嘘（14でApp Router導入、リリースは2025年など）を混ぜたダミー原稿
    dummy_draft = """
    # Next.js 14 の新機能まとめ
    Next.js 14は、2025年1月にVercel社からリリースされた最新のReactフレームワークです。
    このバージョンの最大の目玉は、これまでのPages Routerに代わって「App Router」が初めて導入されたことです。
    また、新しい画像最適化コンポーネント <SuperImage> も追加されました。
    """
    
    print("元のダミー原稿：")
    print("-" * 30)
    print(dummy_draft)
    print("-" * 30 + "\n")
    
    check_result = run_checker_agent(dummy_draft)
    
    print("\n" + "="*50)
    print("🚨 ファクトチェック結果")
    print("="*50 + "\n")
    print(check_result)
