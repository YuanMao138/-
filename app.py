import streamlit as st
from openai import OpenAI

# ----------------- 1. 网页基础设置 -----------------
st.set_page_config(page_title="AI 深度职业规划局", page_icon="🧭", layout="wide")

# 隐藏掉网页右上角的菜单，让它看起来更像一个独立APP
st.markdown("""
    <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
    </style>
""", unsafe_allow_html=True)

st.title("🧭 深度职业规划诊断系统")
st.info("👋 欢迎！请真诚回答以下问题，AI 导师将为你生成一份专属的职业发展报告。")

# ----------------- 2. 这里放你的50道题目 -----------------
# 为了演示方便，我这里只放了几个维度的几道题。
# 你可以把之前生成的50道题，按照这个格式复制粘贴进来。
questions_dict = {
    "第一维度：心流与热情": [
        "1. 在你过去的经历中，哪一次做完某件事后，虽然身体很累，但精神非常亢奋且满足？",
        "2. 如果不考虑金钱和地位，你愿意免费去教别人什么知识或技能？",
        "3. 你看视频、看书或浏览网页时，哪类题材会让你忍不住一直点开，甚至忘记时间？"
    ],
    "第二维度：天赋与优势": [
        "11. 从小到大，你经常被别人夸奖的一个特质是什么？",
        "12. 有什么事情是你觉得很简单，但周围人却觉得很难、很佩服你做到的？"
    ],
    "第三维度：价值观与驱动力": [
        "21. A.钱多无聊 VS B.钱少挑战，当下选哪个？5年后选哪个？",
        "22. 你最不能容忍的工作环境特征是什么？"
    ],
    "第四维度：现实与市场": [
        "31. 你目前的专业或背景，在市场上最直接对应的岗位是什么？"
    ],
    "第五维度：行动与障碍": [
        "41. 阻碍你现在立刻行动的最大恐惧是什么？"
    ]
}

# ----------------- 3. 生成问卷表单 -----------------
user_answers = {}

with st.form("career_form"):
    for category, questions in questions_dict.items():
        st.subheader(category) # 显示维度标题
        for q in questions:
            # 创建一个文本框，key=q 保证每个问题对应唯一的答案
            user_answers[q] = st.text_area(q, height=70, placeholder="请输入你的想法...")
    
    # 提交按钮
    submitted = st.form_submit_button("✨ 生成我的职业规划报告")

# ----------------- 4. 处理点击事件 -----------------
if submitted:
    # 检查是不是所有题目都空着
    valid_answers = [a for a in user_answers.values() if a.strip()]
    
    if len(valid_answers) < 1:
        st.warning("⚠️ 哪怕只回答一个问题，AI 也可以开始分析哦！请至少填一点内容。")
    else:
        # 把用户填的内容拼成一个长字符串
        full_text_input = ""
        for q, a in user_answers.items():
            if a.strip():
                full_text_input += f"【问题】{q}\n【回答】{a}\n\n"

        # 显示“正在思考”的转圈圈
        with st.spinner('AI 正在大脑风暴中，请稍等...'):
            try:
                # 读取我们在 secrets.toml 里藏好的 Key
                api_key = st.secrets["ZHIPU_API_KEY"]
                
                # 连接智谱 AI
                client = OpenAI(
                    api_key=api_key,
                    base_url="https://open.bigmodel.cn/api/paas/v4/"
                )

                # 发送给 AI 的指令
                system_prompt = """
                你是一位犀利、深刻的职业规划导师。请根据用户的回答，生成一份职业诊断报告。
                报告包含：
                1. 职业人格画像（3个关键词）
                2. 核心优势与热情分析
                3. 3条具体的职业路径建议（上中下三策）
                4. 既然用户可能有些迷茫，请给出一句最暖心的鼓励。
                """

                # 开始调用
                response = client.chat.completions.create(
                    model="glm-4",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": full_text_input}
                    ],
                    stream=False
                )

                # 拿到结果并显示
                report_content = response.choices[0].message.content
                
                st.success("✅ 分析完成！")
                st.markdown("---")
                st.markdown(report_content)

            except Exception as e:
                st.error(f"出错了：{e}")
                st.info("请检查你的 secrets.toml 文件里的 API Key 是否正确，或者网络是否通畅。")
