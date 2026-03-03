import os
import time
from dotenv import load_dotenv

# これまでに作った2つのエージェント関数を読み込む
from step2_writer_agent import run_writer_agent
from step3_checker_agent import run_checker_agent

# 環境変数の読み込み
load_dotenv(encoding="utf-8")

def run_multi_agent_system(topic: str):
    """
    ライターとチェッカーを連携させる、マルチエージェント・パイプライン
    """
    print(f"\n🚀 マルチエージェント・システムを起動します...")
    print(f"📋 お題: 「{topic}」\n")
    print("="*50)

    # ----------------------------------------------------------------
    # フェーズ1：ライターエージェントによる執筆（第1稿の作成）
    # ----------------------------------------------------------------
    start_time = time.time()
    
    # 📌 今回追加した「ルーターAI」による専門家の決定
    from step2_writer_agent import determine_persona
    persona = determine_persona(topic)
    print(f"🎯 選ばれた専門家: 【{persona}】")
    
    draft_report = run_writer_agent(topic, persona)
    
    print(f"\n✅ 【{persona}】による第1稿（ドラフト）の作成が完了しました。")
    print("="*50 + "\n")
    
    # ----------------------------------------------------------------
    # フェーズ2：チェッカーエージェントによる事実確認
    # ----------------------------------------------------------------
    check_result = run_checker_agent(draft_report)
    
    print("\n✅ ファクトチェックが完了しました。")
    print("="*50 + "\n")
    
    end_time = time.time()
    
    # ----------------------------------------------------------------
    # 結果の出力
    # ----------------------------------------------------------------
    print("🎉 全てのプロセスが終了しました！ (処理時間: {:.1f}秒)\n".format(end_time - start_time))
    
    # 最終的なマークダウンとしての出力を組み立てる
    final_output = f"""# AI自動リサーチ＆検証レポート
**テーマ**: {topic}

---
{draft_report}

---
{check_result}
"""
    
    # ファイルに保存
    output_filename = "final_report.md"
    with open(output_filename, "w", encoding="utf-8") as f:
        f.write(final_output)
        
    print(f"💾 結果を `{output_filename}` に保存しました。")
    print("（※ファイルを開いて最終的なレポートと検証結果を確認してください！）")

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    
    if not os.environ.get("GEMINI_API_KEY"):
        print("⚠️ エラー: GEMINI_API_KEY が設定されていません。")
        exit(1)
        
    # テスト用のテーマを設定して実行
    # 例：「GPT-4o」や「Apple Vision Pro」など、検索しないと分からない最新の・誤解されやすい話題がおすすめです
    test_topic = "Claude 3.5 Sonnet の最新アップデートと主な性能"
    
    run_multi_agent_system(test_topic)
