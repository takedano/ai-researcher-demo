import os
import streamlit as st
from dotenv import load_dotenv

# 環境変数の読み込み
load_dotenv(encoding="utf-8")

# 🌍 【公開用】APIキーの読み込み設定
# Streamlit Community Cloudの「Secrets」の値を優先し、なければローカルの .env の GEMINI_PUBLIC_API_KEY を使います
public_api_key = ""
try:
    public_api_key = st.secrets["GEMINI_API_KEY"]
except:
    public_api_key = os.environ.get("GEMINI_PUBLIC_API_KEY")

# 読み込んだ公開用キーを、裏で動くプログラムに渡すために環境変数に上書きセット
if public_api_key:
    os.environ["GEMINI_API_KEY"] = public_api_key
else:
    st.error("⚠️ 公開用のAPIキーが設定されていません。Streamlit CloudのSecrets、またはローカルの`.env`ファイルに `GEMINI_PUBLIC_API_KEY` を設定してください。")
    st.stop()

# キーをセットした後にエージェント機能を読み込む
from step2_writer_agent import run_writer_agent, determine_persona
from step3_checker_agent import run_checker_agent

# 🎨 カスタムCSS（おしゃれなデザインの適用）
st.set_page_config(page_title="【デモ版】AI エージェント", page_icon="🤖", layout="centered")
st.markdown("""
<style>
    .stApp { background-color: #f8f9fa; font-family: 'Helvetica Neue', Arial, sans-serif; }
    h1 { color: #2c3e50; font-weight: 700; text-align: center; padding-bottom: 20px; border-bottom: 2px solid #e2e8f0; margin-bottom: 30px; }
    .stTextInput > div > div > input { border-radius: 12px; border: 2px solid #cbd5e1; padding: 15px 20px; font-size: 16px; transition: all 0.3s ease; }
    .stTextInput > div > div > input:focus { border-color: #3b82f6; box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.2); }
    button[kind="primary"] { background: linear-gradient(135deg, #6366f1 0%, #3b82f6 100%); color: white; font-weight: bold; border-radius: 12px; padding: 10px 24px; border: none; transition: transform 0.2s ease, box-shadow 0.2s ease; }
    button[kind="primary"]:hover { transform: translateY(-2px); box-shadow: 0 10px 15px -3px rgba(59, 130, 246, 0.4); }
    .report-card { background-color: white; padding: 30px; border-radius: 16px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06); margin-top: 20px; }
    .demo-badge { background-color: #f59e0b; color: white; padding: 5px 10px; border-radius: 20px; font-size: 12px; font-weight: bold; vertical-align: middle; margin-left: 10px;}
</style>
""", unsafe_allow_html=True)

# タイトル
st.markdown("<h1>🤖 AI リサーチャー <span class='demo-badge'>無料公開デモ版</span></h1>", unsafe_allow_html=True)

st.markdown("<p style='text-align: center; color: #64748b; font-size: 1.1em; margin-bottom: 30px;'>2つのAIが連携して、高品質で正確なレポートを全自動で作成します。<br><small>※このアプリはデモ用のため、1日の利用回数に制限があります。</small></p>", unsafe_allow_html=True)

col1, col2, col3 = st.columns([1, 10, 1])

with col2:
    st.markdown("### 💡 何について調べますか？")
    topic = st.text_input("テーマを入力", placeholder="例: 最新の生成AIトレンド", label_visibility="collapsed")
    
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        start_btn = st.button("✨ リサーチを開始する", type="primary", use_container_width=True)

if start_btn:
    if not topic:
        st.toast("テーマを入力してください！", icon="⚠️")
    else:
        progress_container = st.container()
        has_error = False
        
        with progress_container:
            st.markdown("<br>", unsafe_allow_html=True)
            with st.status("✍️ ライターAIが情報を収集・執筆しています...", expanded=True) as status:
                st.write("最適な専門家の役割（ペルソナ）を決定中...")
                persona = determine_persona(topic)
                st.write(f"🎯 選ばれた専門家: **【{persona}】**")
                
                st.write("検索エンジンにアクセス中...")
                draft_report = run_writer_agent(topic, persona)
                
                # エラー（特に制限オーバー）の検知
                if "429" in draft_report or "RESOURCE_EXHAUSTED" in draft_report:
                    status.update(label="🛑 本日の利用制限に達しました", state="error", expanded=True)
                    has_error = True
                else:
                    status.update(label=f"✅ 【{persona}】による第1稿の執筆完了", state="complete", expanded=False)
            
            if not has_error:
                with st.status("🕵️ チェッカーAIが事実確認（ファクトチェック）を実行中...", expanded=True) as status:
                    st.write("怪しい記述をピックアップし、再検索中...")
                    check_result = run_checker_agent(draft_report)
                    
                    if "429" in check_result or "RESOURCE_EXHAUSTED" in check_result:
                        status.update(label="🛑 本日の利用制限に達しました", state="error", expanded=True)
                        has_error = True
                    else:
                        status.update(label="✅ ファクトチェック完了", state="complete", expanded=False)
        
        if has_error:
             st.error("### 🙇 本日のデモ利用枠が終了しました。\n大変申し訳ありませんが、デモ版アプリに設定されているAIの「無料枠」の1日の上限に達してしまいました。明日になるとリセットされますので、また明日お試しください！")
        else:
            st.snow()
            
        # エラーが起きても、第1稿が完成していれば表示する（せっかくの成果物を無駄にしないため）
        if "draft_report" in locals() and not ("429" in draft_report or "RESOURCE_EXHAUSTED" in draft_report):
            st.markdown("<div class='report-card'>", unsafe_allow_html=True)
            st.header("📑 完成した第1稿レポート")
            st.markdown(draft_report)
            st.markdown("</div>", unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
        # ファクトチェックが正常に終わっていれば表示する
        if "check_result" in locals() and not ("429" in check_result or "RESOURCE_EXHAUSTED" in check_result):
            st.markdown("<div class='report-card' style='border-left: 5px solid #ef4444;'>", unsafe_allow_html=True)
            st.header("🚨 ファクトチェック結果")
            st.markdown(check_result)
            st.markdown("</div>", unsafe_allow_html=True)
