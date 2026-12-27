import html
import time

import streamlit as st

from agent import AgentError, stream_story

st.set_page_config(page_title="Kahani Ghar", page_icon="📖", layout="centered")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Nastaliq+Urdu:wght@400;700&display=swap');
.stApp{background:linear-gradient(#0F3D3E 0 290px,#E8F1EC 290px)}
.story,.story p{font-family:'Noto Nastaliq Urdu',serif!important}
.hero{text-align:center;padding:0 0 1rem}
.hero h1{color:#F6C453;font-size:3rem;padding:0}
.hero p{color:#fff}
[data-testid="stForm"]{background:#fff;border:0;border-radius:22px;box-shadow:0 14px 34px #0F3D3E33;padding:1.5rem}
.story{direction:rtl;background:#FFFDF7;color:#1C2B2A;border:3px double #B8862B;border-radius:8px;padding:2rem clamp(1rem,5vw,3rem);margin:1rem 0;box-shadow:0 10px 30px #0F3D3E26}
.story h2{font-family:'Noto Nastaliq Urdu',serif!important;text-align:center;color:#0F3D3E;line-height:2.4;border-bottom:1px solid #B8862B}
.story p{font-size:1.25rem;line-height:2.7;text-align:justify;margin:0 0 1rem}
</style>
<div class="hero"><h1>Kahani Ghar</h1><p>Type a topic in Roman Urdu and get a beautiful story in Urdu</p></div>""",
            unsafe_allow_html=True)

api_key = st.secrets.get("GEMINI_API_KEY", "")
if not api_key:
    st.error("Add GEMINI_API_KEY to Secrets.")
    st.stop()

KINDS = {"Adventure": "adventure", "Moral": "moral tale", "Comedy": "comedy",
         "Mystery": "mystery", "Folk tale": "folk tale", "Science fiction": "science fiction"}
AUDIENCES = {"Children": "children", "Teenagers": "teenagers", "Adults": "adults"}
LENGTHS = {"Short": 300, "Medium": 600, "Long": 1000}


def render(text: str) -> str:
    title, _, body = text.strip().partition("\n")
    paragraphs = "".join(f"<p>{html.escape(p.strip())}</p>" for p in body.split("\n") if p.strip())
    return f'<div class="story" lang="ur"><h2>{html.escape(title)}</h2>{paragraphs}</div>'


with st.form("create"):
    topic = st.text_input("Story topic", max_chars=200, placeholder="e.g. aik chota jugnu jo andhere se darta tha")
    c1, c2, c3 = st.columns(3)
    kind = c1.selectbox("Genre", list(KINDS))
    audience = c2.selectbox("Readers", list(AUDIENCES))
    length = c3.selectbox("Length", list(LENGTHS), index=1)
    go = st.form_submit_button("Write story", type="primary", width="stretch")

page = st.empty()
if go:
    wait = 20 - (time.time() - st.session_state.get("last", 0))
    if not topic.strip():
        st.warning("Type a story topic first.")
    elif wait > 0:
        st.warning(f"Please wait {int(wait) + 1} seconds.")
    else:
        st.session_state.last = time.time()
        try:
            text = ""
            with st.spinner("Writing your story"):
                for _, text in stream_story(api_key, topic.strip(), KINDS[kind], AUDIENCES[audience], LENGTHS[length]):
                    page.markdown(render(text), unsafe_allow_html=True)
            st.session_state.story = text
        except AgentError as e:
            page.empty()
            st.error(str(e))

if story := st.session_state.get("story"):
    page.markdown(render(story), unsafe_allow_html=True)
    st.download_button("Download story", story.encode("utf-8-sig"), "kahani.txt", "text/plain", width="stretch")
