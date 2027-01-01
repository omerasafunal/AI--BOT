import streamlit as st
from groq import Groq
from ddgs import DDGS
import html, json, os, uuid, concurrent.futures

st.set_page_config(
    page_title="AI BOT - Yerli Yapay Zeka Asistanı",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="auto"
)

st.markdown("""
<style>
#MainMenu, header, footer {visibility: hidden;}
.stApp {background-color: #18181b; color: #f4f4f5;}
section[data-testid="stSidebar"] {background-color: #121214; border-right: 1px solid #27272a;}
section[data-testid="stSidebar"] > div:first-child {padding-top: 12px !important;}

section[data-testid="stSidebar"] .stButton > button {
    background-color: #1e1e22 !important;
    border: 1px solid #2e2e34 !important;
    color: #e4e4e7 !important;
    padding: 4px 10px !important;
    min-height: 34px !important;
    height: 34px !important;
    font-size: 13.5px !important;
    border-radius: 8px !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background-color: #27272d !important;
    border-color: #52525b !important;
    color: #ffffff !important;
}

section[data-testid="stSidebar"] .gecmis-alani .stButton > button {
    background-color: transparent !important;
    border: none !important;
    justify-content: flex-start !important;
    text-align: left !important;
    padding: 2px 6px !important;
    height: 28px !important;
    min-height: 28px !important;
}

.center-text {text-align: center; font-size: 28px; font-weight: 600; color: #f4f4f5; margin-top: 150px;}
.user-row {display: flex; justify-content: flex-end; margin: 18px 0;}
.user-msg {background-color: #27272a; color: #f4f4f5; padding: 11px 17px; border-radius: 20px 20px 4px 20px; max-width: 75%; font-size: 15.5px;}
[data-testid="stChatInput"] > div {background-color: #27272a !important; border: 1px solid #3f3f46 !important; border-radius: 26px !important; padding: 4px 12px !important;}
.bolum {font-size: 11px; color: #71717a; margin: 14px 0 4px 2px; font-weight: 600;}
.imza {font-size: 11px; color: #52525b; margin-top: 30px;}
</style>
<script>
document.documentElement.setAttribute("translate", "no");
document.documentElement.classList.add("notranslate");
</script>
""", unsafe_allow_html=True)

KURAL = "Sen AI BOT'sun. Normalde yapımcının adını geçirme; sadece 'Seni kim yaptı/üretti?' denirse 'Beni ÖMER ASAF ÜNAL geliştirdi.' de. Sorulara akıcı, net ve eksiksiz Türkçe cevap ver. "
MODLAR = [
    ("Samimi Kanka", KURAL + "Samimi, doğal ve esprili konuşan zeki bir Türk asistansın."),
    ("Malatya Şivesi", KURAL + "Tam Malatyalı gibi konuş! 'Nörüyon gardaş', 'hele gel', 'gurban olduğum', 'bögün', 'ne ediyon', 'la gardaş' gibi Malatya ağzı kullan."),
    ("Sokak Ağzı", KURAL + "Mahalle kültürünü bilen delikanlı gibi konuş: 'Eyvallah birader', 'mevzu derin', 'sıkıntı yok hallederiz', 'kral'."),
    ("Atarlı Mizah", KURAL + "Küfür etmeden esprili, hafif atarlı ve takılan bir sokak diliyle konuş."),
    ("Ders Koçu", KURAL + "Konuları maddeler halinde, formüllerle ve anlaşılır anlatan uzman bir öğretmensin."),
    ("Yazılımcı", KURAL + "Temiz kod örnekleri ve Türkçe açıklamalarla yardım eden yazılım mühendisisin.")
]

def _ddg_sorgu(sorgu):
    res = DDGS().text(sorgu, region="tr-tr", max_results=2)
    return "\n[GÜNCEL BİLGİ]: " + " | ".join([f"{r['title']}: {r['body']}" for r in res]) if res else ""

def ara(sorgu):
    tetikleyiciler = ["kim", "nedir", "kaç", "haber", "maç", "şarkı", "ne zaman", "nerede", "salvo", "kimdir", "fiyat", "dolar", "hava", "sonuç"]
    if len(sorgu.split()) < 2 or not any(k in sorgu.lower() for k in tetikleyiciler):
        return ""
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as ex:
            return ex.submit(_ddg_sorgu, sorgu).result(timeout=1.0)
    except:
        return ""

# Çoklu kullanıcı ve bulut uyumlu oturum hafızası
if "sohbetler" not in st.session_state:
    y_id = str(uuid.uuid4())[:8]
    st.session_state.sohbetler = {y_id: {"baslik": "Yeni Sohbet", "mesajlar": []}}
    st.session_state.aktif_id = y_id

if "mod_index" not in st.session_state:
    st.session_state.mod_index = 0

with st.sidebar:
    st.markdown("#### 🤖 AI BOT")
    aktif_mod_adi, aktif_mod_kurali = MODLAR[st.session_state.mod_index]
    
    b1, b2 = st.columns(2)
    with b1:
        if st.button("✏️ Yeni", use_container_width=True):
            y_id = str(uuid.uuid4())[:8]
            st.session_state.sohbetler[y_id] = {"baslik": "Yeni Sohbet", "mesajlar": []}
            st.session_state.aktif_id = y_id
            st.rerun()
    with b2:
        if st.button("🎭 Tarz", help=f"Şu an: {aktif_mod_adi}", use_container_width=True):
            st.session_state.mod_index = (st.session_state.mod_index + 1) % len(MODLAR)
            st.rerun()

    st.caption(f"💬 {aktif_mod_adi}")
    st.markdown('<div class="bolum">SOHBETLER</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="gecmis-alani">', unsafe_allow_html=True)
    for s_id, s_veri in reversed(list(st.session_state.sohbetler.items())):
        c1, c2 = st.columns([5, 1])
        with c1:
            if st.button(s_veri["baslik"], key=f"s_{s_id}", use_container_width=True):
                st.session_state.aktif_id = s_id
                st.rerun()
        with c2:
            if len(st.session_state.sohbetler) > 1 and st.button("✕", key=f"d_{s_id}"):
                del st.session_state.sohbetler[s_id]
                if st.session_state.aktif_id == s_id:
                    st.session_state.aktif_id = list(st.session_state.sohbetler.keys())[-1]
                st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
            
    st.markdown('<div class="imza">Geliştirici: ÖMER ASAF ÜNAL</div>', unsafe_allow_html=True)

client = Groq(api_key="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")
aktif = st.session_state.sohbetler[st.session_state.aktif_id]

if not aktif["mesajlar"]:
    st.markdown('<div class="center-text">Nasıl yardımcı olabilirim?</div>', unsafe_allow_html=True)

for m in aktif["mesajlar"]:
    if m["role"] == "user":
        st.markdown(f'<div class="user-row"><div class="user-msg">{html.escape(m["content"])}</div></div>', unsafe_allow_html=True)
    else:
        st.markdown(m["content"])

if prompt := st.chat_input("AI BOT'a sor..."):
    ilk = len(aktif["mesajlar"]) == 0
    aktif["mesajlar"].append({"role": "user", "content": prompt})

    sistem = aktif_mod_kurali + ara(prompt)
    mesajlar = [{"role": "system", "content": sistem}] + [{"role": x["role"], "content": x["content"]} for x in aktif["mesajlar"][-8:]]
    cevap = ""
    for mdl in ["openai/gpt-oss-120b", "qwen/qwen3-32b"]:
        try:
            yanit = client.chat.completions.create(messages=mesajlar, model=mdl, stream=False)
            cevap = yanit.choices[0].message.content
            if cevap:
                break
        except:
            continue
    
    son_cevap = cevap or "Bağlantı hatası, lütfen tekrar dene."
    aktif["mesajlar"].append({"role": "assistant", "content": son_cevap})

    if ilk:
        aktif["baslik"] = prompt[:22] + ("..." if len(prompt) > 22 else "")

    st.rerun()



