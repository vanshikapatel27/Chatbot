import streamlit as st
import sqlite3

conn = sqlite3.connect("users.db", check_same_thread=False)
c = conn.cursor()
c.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT)")
conn.commit()

def add_user(username, password):
    c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
    conn.commit()

def login_user(username, password):
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    return c.fetchone()

def login_page():
    st.title("🔐 Login to Mental Health Chatbot")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if login_user(username, password):
            st.session_state.logged_in = True
            st.session_state.username = username
            st.success("✅ Login Successful")
            st.rerun()
        else:
            st.error("❌ Invalid username or password")

    if st.button("Create New Account"):
        st.session_state.page = "signup"
        st.rerun()

def signup_page():
    st.title("📝 Create Account")

    username = st.text_input("Create Username")
    password = st.text_input("Create Password", type="password")

    if st.button("Sign Up"):
        try:
            add_user(username, password)
            st.success("✅ Account created! Please login.")
            st.session_state.page = "login"
            st.rerun()
        except:
            st.error("⚠ Username already exists")

    if st.button("Back to Login"):
        st.session_state.page = "login"
        st.rerun()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "page" not in st.session_state:
    st.session_state.page = "login"

if not st.session_state.logged_in:
    if st.session_state.page == "login":
        login_page()
    else:
        signup_page()
    st.stop()

import streamlit as st
import ollama
import base64

if "chat" not in st.session_state:
    st.session_state.chat = []

if "last_music_link" not in st.session_state:
    st.session_state.last_music_link = None

   
st.write(f"👤 Logged in as: {st.session_state.username}")
if st.button("🚪 Logout"):
    st.session_state.logged_in = False
    st.rerun() 

st.set_page_config(page_title="Mental Health Chatbot")

def get_base64(file):
    with open(file, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()

bg = get_base64("background1.avif")

st.markdown(f"""
<style>
.stApp {{
    background: url("data:image/avif;base64,{bg}") no-repeat center center fixed;
    background-size: cover;
}}

.chat-box {{
    background: white;
    padding: 14px;
    border-radius: 12px;
    margin: 8px 0;
    width: fit-content;
    max-width: 80%;
    font-size: 16px;
}}

.user-msg {{
    background: #dcf8c6;
    margin-left: auto;
}}

.ai-msg {{
    background: #ffffff;
    border: 1px solid #ececec;
}}
</style>
""",
unsafe_allow_html=True,
)
st.markdown("<h2 style='text-align:center;'>💙 Mental Health Support Chat 💙</h2>", 
    unsafe_allow_html=True)

def suggest_music(user_text):
    user_text = user_text.lower()
    if any(w in user_text for w in ["sad", "alone", "upset", "hurt", "cry"]):
        return "Sad / Healing Playlist 🎧\nhttps://www.youtube.com/watch?v=hLQl3WQQoQ0"
    elif any(w in user_text for w in ["anxiety", "panic", "nervous", "worry"]):
        return "Calm Anxiety Relief Music 🌿\nhttps://www.youtube.com/watch?v=2OEL4P1Rz04"
    elif any(w in user_text for w in ["stress", "tired", "overthinking", "pressure"]):
        return "Stress Relief Music 🌊\nhttps://www.youtube.com/watch?v=lFcSrYw-ARY"
    elif any(w in user_text for w in ["happy", "good", "excited"]):
        return "Happy Chill Vibes 😊\nhttps://www.youtube.com/watch?v=jfKfPfyJRdk"
    elif "relax" in user_text or "meditation" in user_text:
        return "Meditation Music 🧘\nhttps://www.youtube.com/watch?v=inpok4MKVLM"
    return None

def search_youtube_music(query):
    return f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}+song"

def generate_affirmation():
    prompt = "Provide a positive affirmation to encourage someone feeling stressed."
    res = ollama.chat(model="llama3.2:1b", messages=[{"role": "user", "content": prompt}])
    return res["message"]["content"]

def generate_meditation():
    prompt = "Provide a 3-minute guided meditation script to relax the mind."
    res = ollama.chat(model="llama3.2:1b", messages=[{"role": "user", "content": prompt}])
    return res["message"]["content"]

def chat_with_ai(msg):
    st.session_state.chat.append({"role": "user", "content": msg})
    music = suggest_music(msg)
    if music:
        st.session_state.chat.append(
            {"role": "assistant", "content": f"🎵 Based on your mood, here's a song:\n{music}"})
        return
    res = ollama.chat(model="llama3.2:1b", messages=st.session_state.chat)
    reply = res["message"]["content"]
    st.session_state.chat.append({"role": "assistant", "content": reply})
    return reply

for m in st.session_state.chat:
    if m["role"] == "user":
        st.markdown(f"<div class='chat-box user-msg'>{m['content']}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='chat-box ai-msg'>{m['content']}</div>", unsafe_allow_html=True)

if "user_msg" not in st.session_state:
    st.session_state["user_msg"] = ""        

if "clear_input" not in st.session_state:
    st.session_state["clear_input"] = False   

if st.session_state["clear_input"]:
    st.session_state["user_msg"] = ""        
    st.session_state["clear_input"] = False

msg = st.text_input("Type your feelings...", key="user_msg")

if st.button("Send") and msg:
    with st.spinner("Thinking for better result..."):
        chat_with_ai(msg)                     
    st.session_state["clear_input"] = True
    st.rerun()

if "music_input" not in st.session_state:
    st.session_state.music_input = ""

with st.form(key="music_form", clear_on_submit=True):
    music_query = st.text_input("🎵 Search music you want to listen:")
    music_submit = st.form_submit_button("Get Music 🎶")

    if music_submit and music_query.strip():
        link = search_youtube_music(music_query)
        st.success(f"✅ Your YouTube Music Search Link: {link}")
        st.session_state.music_input = ""  # clear input

if st.session_state.get("last_music_link"):
    st.success(f"✅ Your YouTube Music Search Link: {st.session_state['last_music_link']}")

    st.session_state.last_music_link = None

col1, col2 = st.columns(2)
with col1:
    if st.button("💖 Positive Affirmation"):
        st.info(generate_affirmation())

with col2:
    if st.button("🧘 Guided Meditation"):
        st.info(generate_meditation())