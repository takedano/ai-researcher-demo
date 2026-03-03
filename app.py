import os
import streamlit as st
from dotenv import load_dotenv

from step2_writer_agent import run_writer_agent, determine_persona
from step3_checker_agent import run_checker_agent

# 環境変数の読み込み
load_dotenv(encoding="utf-8")

# Streamlitのページ設定
st.set_page_config(
    page_title="AI ファクトチェック・エージェント",
    page_icon="🤖",
    layout="centered"
)

# 🎨 カスタムCSS（おしゃれなデザインの適用）
st.markdown("""
<style>
    /* メイン背景とフォントの調整 */
    .stApp {
        background-color: #f8f9fa;
        font-family: 'Helvetica Neue', Arial, sans-serif;
    }
    
    /* タイトルの装飾 */
    h1 {
        color: #2c3e50;
        font-weight: 700;
        text-align: center;
        padding-bottom: 20px;
        border-bottom: 2px solid #e2e8f0;
        margin-bottom: 30px;
    }
    
    /* 入力フィールドのカスタマイズ */
    .stTextInput > div > div > input {
        border-radius: 12px;
        border: 2px solid #cbd5e1;
        padding: 15px 20px;
        font-size: 16px;
        transition: all 0.3s ease;
    }
    .stTextInput > div > div > input:focus {
        border-color: #3b82f6;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.2);
    }
    
    /* プライマリボタンのカスタマイズ */
    button[kind="primary"] {
        background: linear-gradient(135deg, #6366f1 0%, #3b82f6 100%);
        color: white;
        font-weight: bold;
        border-radius: 12px;
        padding: 10px 24px;
        border: none;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    button[kind="primary"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(59, 130, 246, 0.4);
    }
    
    /* カード風のコンテナ */
    .report-card {
        background-color: white;
        padding: 30px;
        border-radius: 16px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        margin-top: 20px;
    }
</style>
""", unsafe_allow_html=True)

# タイトル
st.title("🤖 AI エージェント・リサーチャー")

# 中央揃えの説明文
st.markdown("<p style='text-align: center; color: #64748b; font-size: 1.1em; margin-bottom: 30px;'>2つのAIが連携して、高品質で正確なレポートを全自動で作成します。</p>", unsafe_allow_html=True)

# APIキーの警告
if not os.environ.get("GEMINI_API_KEY"):
    st.error("⚠️ 環境変数 `GEMINI_API_KEY` が設定されていません。`.env` ファイルを確認してください。")
    st.stop()

# レイアウト用のカラムを作成（入力を中央に寄せる）
col1, col2, col3 = st.columns([1, 10, 1])

with col2:
    st.markdown("### 💡 何について調べますか？")
    topic = st.text_input("テーマを入力", placeholder="例: 最新の生成AIトレンド", label_visibility="collapsed")
    
    # 実行ボタンを中央に配置
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        start_btn = st.button("✨ リサーチを開始する", type="primary", use_container_width=True)

if start_btn:
    if not topic:
        st.toast("テーマを入力してください！", icon="⚠️")
    else:
        # プログレス表示用のコンテナ
        progress_container = st.container()
        
        with progress_container:
            st.markdown("<br>", unsafe_allow_html=True)
            # フェーズ1：ライターの執筆
            with st.status("✍️ ライターAIが情報を収集・執筆しています...", expanded=True) as status:
                st.write("最適な専門家の役割（ペルソナ）を決定中...")
                persona = determine_persona(topic)
                st.write(f"🎯 選ばれた専門家: **【{persona}】**")
                
                st.write("検索エンジンにアクセス中...")
                draft_report = run_writer_agent(topic, persona)
                status.update(label=f"✅ 【{persona}】による第1稿の執筆完了", state="complete", expanded=False)
            
            # フェーズ2：チェッカーの検証
            with st.status("🕵️ チェッカーAIが事実確認（ファクトチェック）を実行中...", expanded=True) as status:
                st.write("怪しい記述をピックアップし、再検索中...")
                check_result = run_checker_agent(draft_report)
                status.update(label="✅ ファクトチェック完了", state="complete", expanded=False)
        
        st.snow() # おしゃれな完了アニメーション
        
        # 最終結果の表示（カスタムCSSを適用したカード風レイアウト）
        st.markdown("<div class='report-card'>", unsafe_allow_html=True)
        st.header("📑 完成したレポート")
        st.markdown(draft_report)
        st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        st.markdown("<div class='report-card' style='border-left: 5px solid #ef4444;'>", unsafe_allow_html=True)
        st.header("🚨 ファクトチェック結果")
        st.markdown(check_result)
        st.markdown("</div>", unsafe_allow_html=True)
