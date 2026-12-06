"""İsteğe bağlı arayüz: streamlit run app.py"""

import streamlit as st

from ceviri_bellegi.data import read_jsonl
from ceviri_bellegi.experiments import DEFAULT_METHODS
from ceviri_bellegi.normalize import tidy_dots
from ceviri_bellegi.paths import ARTIFACTS_DIR, PROCESSED_DIR, SRC_LANG
from ceviri_bellegi.retrievers import build_retriever

st.set_page_config(page_title="Altyazı çeviri belleği", layout="wide")


@st.cache_resource
def load(method: str):
    memory = read_jsonl(PROCESSED_DIR / "memory.jsonl")
    retriever = build_retriever(method, cache_dir=ARTIFACTS_DIR / "embeddings")
    retriever.fit([m["src"] for m in memory], SRC_LANG)
    return memory, retriever


st.title("Eğitim altyazıları için çeviri belleği önerisi")
method = st.selectbox("Yöntem", [m for m in DEFAULT_METHODS if m != "random"])
text = st.text_input("Çevrilecek İngilizce altyazı tümcesi",
                     "So let's figure out what the area of this triangle is.")
k = st.slider("Öneri sayısı", 1, 10, 5)

if text.strip():
    memory, retriever = load(method)
    ids, scores = retriever.search([text], SRC_LANG, k=k)
    st.table([{"skor": round(float(s), 3), "bellekteki kaynak tümce": tidy_dots(memory[i]["src"]),
               "önerilen çeviri": tidy_dots(memory[i]["tgt"])} for i, s in zip(ids[0], scores[0])])
    st.caption("Skor olasılık değildir; yalnız bu sorgu içindeki sıralamayı belirler.")
