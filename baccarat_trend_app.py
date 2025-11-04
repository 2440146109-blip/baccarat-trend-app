import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
import io
import time

st.set_page_config(page_title="百家乐走势分析助手", page_icon="🎴", layout="centered")

st.title("🎴 百家乐走势分析助手（网页版）")
st.write("点击下方按钮添加最新结果，系统自动绘制走势与分析。数据可导出，支持在 Streamlit Cloud / Replit 上一键部署。")

# Initialize session state for results and a simple local "autosave" timestamp
if "results" not in st.session_state:
    st.session_state["results"] = []
if "last_saved" not in st.session_state:
    st.session_state["last_saved"] = None

# Buttons for input actions
col1, col2, col3, col4, col5 = st.columns([1,1,1,1,1])
with col1:
    if st.button("🔴 庄"):
        st.session_state["results"].append("庄")
with col2:
    if st.button("🔵 闲"):
        st.session_state["results"].append("闲")
with col3:
    if st.button("🟢 和"):
        st.session_state["results"].append("和")
with col4:
    if st.button("↩️ 撤销上一步"):
        if st.session_state["results"]:
            st.session_state["results"].pop()
with col5:
    if st.button("🧹 清空全部"):
        st.session_state["results"] = []

st.markdown("---")

# Manual input area (paste comma separated history)
with st.expander("📥 手动输入或粘贴历史记录（可选）"):
    manual = st.text_area("例如：庄,闲,闲,庄,和,庄", value="")
    if st.button("导入历史（替换当前）"):
        parsed = [x.strip() for x in manual.split(",") if x.strip()]
        if parsed:
            st.session_state["results"] = parsed
            st.success(f"已导入 {len(parsed)} 条记录。")
        else:
            st.warning("未检测到有效数据。")

results = st.session_state["results"]

# Main display
if len(results) == 0:
    st.warning("暂无走势数据，请点击上方按钮或导入历史记录以开始。")
else:
    df = pd.DataFrame(results, columns=["结果"])
    counts = df["结果"].value_counts()
    total = len(results)

    st.subheader("📊 当前走势统计")
    stats_df = pd.DataFrame({
        "项目": ["庄", "闲", "和"],
        "次数": [counts.get("庄",0), counts.get("闲",0), counts.get("和",0)],
        "占比(%)": [
            round(counts.get("庄",0)/total*100,2),
            round(counts.get("闲",0)/total*100,2),
            round(counts.get("和",0)/total*100,2),
        ]
    })
    st.dataframe(stats_df, use_container_width=True)

    # Plot trend
    st.subheader("📈 庄闲走势图")
    color_map = {"庄": "red", "闲": "blue", "和": "green"}
    y_values = [1 if r=="庄" else -1 if r=="闲" else 0 for r in results]
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.plot(range(1, len(results)+1), y_values, "o-", color="gray", linewidth=1, markersize=6)
    for i, r in enumerate(results):
        ax.text(i+1, 1.2 if r=="庄" else -1.2 if r=="闲" else 0.2, r, color=color_map[r], ha="center", fontsize=9)
    ax.set_yticks([])
    ax.set_xlabel("局数（旧 → 新）")
    ax.set_title("庄(红) / 闲(蓝) / 和(绿) 走势")
    ax.margins(x=0.02)
    st.pyplot(fig)

    # Recent-window stats
    st.subheader("🔎 窗口统计与趋势（可调）")
    col_a, col_b = st.columns([2,1])
    with col_a:
        window = st.number_input("统计窗口大小（最近 N 局）", min_value=3, max_value=max(3, total), value=min(10, total))
    with col_b:
        show_raw = st.checkbox("显示原始序列（倒序）", value=False)

    recent = results[-window:]
    recent_counts = pd.Series(recent).value_counts()
    st.write(f"最近 {window} 局：")
    st.write({
        "庄": int(recent_counts.get("庄",0)),
        "闲": int(recent_counts.get("闲",0)),
        "和": int(recent_counts.get("和",0))
    })

    # Simple "probability tendency" (teaching only)
    st.markdown("**统计倾向（教学提示）**：以下为基于历史频次计算的倾向，仅为参考，不构成预测或投注建议。")
    p_zhuang = round(recent_counts.get("庄",0)/window * 100, 2)
    p_xian = round(recent_counts.get("闲",0)/window * 100, 2)
    p_he = round(recent_counts.get("和",0)/window * 100, 2)
    st.metric("最近窗口-庄 概率(%)", f"{p_zhuang}%")
    st.metric("最近窗口-闲 概率(%)", f"{p_xian}%")
    st.metric("最近窗口-和 概率(%)", f"{p_he}%")

    # Streak detection
    last = results[-1]
    streak = 1
    for i in range(len(results)-2, -1, -1):
        if results[i] == last:
            streak += 1
        else:
            break
    bias = counts.get("庄",0) - counts.get("闲",0)
    trend_text = f"最近连续 {streak} 局为「{last}」。"
    if bias > max(2, total*0.05):
        trend_text += " 整体走势偏向『庄』。"
    elif bias < -max(2, total*0.05):
        trend_text += " 整体走势偏向『闲』。"
    else:
        trend_text += " 当前走势较平衡。"
    st.success(trend_text)

    # Export / download options
    st.subheader("⬇️ 导出与保存")
    csv_buf = io.StringIO()
    df.to_csv(csv_buf, index=False)
    csv_bytes = csv_buf.getvalue().encode("utf-8")
    st.download_button("下载 CSV（历史记录）", data=csv_bytes, file_name="baccarat_history.csv", mime="text/csv")

    # Simple local autosave note (session-based)
    if st.button("保存当前会话（session）"):
        st.session_state["last_saved"] = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    if st.session_state.get("last_saved"):
        st.caption(f"最后保存（session）时间：{st.session_state['last_saved']}（session 内有效）")

st.markdown("---")
st.caption("📘 本工具仅供教学用途，用于理解统计与概率分布，不用于任何博彩预测或投注建议。")
