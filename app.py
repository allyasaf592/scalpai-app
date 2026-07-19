import streamlit as st
from PIL import Image
import numpy as np
import hashlib
import io
import os
import base64
import time

# ============================================================
# KONFIGURASI HALAMAN
# ============================================================
st.set_page_config(
    page_title="ScalpAI - AI Hair & Scalp Analyzer",
    page_icon="🧑‍⚕️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ============================================================
# KONSTANTA
# ============================================================
CLASSES = [
    "Alopecia Areata",
    "Folliculitis",
    "Normal / Sehat",
    "Psoriasis",
    "Seborrheic Dermatitis",
    "Tinea Capitis",
]

DISEASE_INFO = {
    "Alopecia Areata": {
        "icon": "🕳️",
        "icon_svg": """<svg viewBox="0 0 32 32" width="30" height="30">
            <path d="M20 6 C13 9 10 14 12 19 C13 21.5 16 22 16 25" fill="none"
                  stroke="var(--teal-700)" stroke-width="2.2" stroke-linecap="round"/>
            <circle cx="16" cy="26" r="1.8" fill="var(--teal-700)"/>
        </svg>""",
        "short": "Kondisi autoimun yang menyebabkan kerontokan rambut berbentuk bulat pada kulit kepala.",
        "deskripsi": (
            "Alopecia areata adalah penyakit autoimun yang terjadi ketika sistem imun "
            "menyerang folikel rambut sehingga menyebabkan kerontokan rambut tanpa "
            "jaringan parut. Gejala utamanya berupa satu atau lebih area kerontokan "
            "rambut berbentuk bulat atau oval dengan batas yang jelas pada kulit kepala. "
            "Area tersebut umumnya tetap tampak normal tanpa sisik maupun kemerahan."
        ),
        "saran": [
            "Cuci dan rawat rambut secara teratur dengan lembut",
            "Hindari penggunaan alat penata rambut bersuhu tinggi atau gaya rambut yang menarik rambut terlalu kencang",
            "Gunakan produk perawatan rambut yang lembut dan hindari penggunaan bahan kimia yang keras pada rambut",
            "Lindungi area kulit kepala yang mengalami kerontokan dari paparan sinar matahari dengan menggunakan topi atau tabir surya",
            "Kelola stres untuk membantu menjaga kesehatan secara keseluruhan",
            "Konsultasikan dengan dokter apabila gejala tidak membaik atau semakin parah",
        ],
        "sumber": [
            ("DermNet NZ", "https://dermnetnz.org/topics/alopecia-areata"),
            ("Cleveland Clinic", "https://health.clevelandclinic.org/alopecia-areata-self-care"),
        ],
    },
    "Seborrheic Dermatitis": {
        "icon": "🧴",
        "icon_svg": """<svg viewBox="0 0 32 32" width="30" height="30">
            <path d="M16 6 C11 13 9 17 9 20 a7 7 0 0 0 14 0 c0 -3 -2 -7 -7 -14 Z" fill="none" stroke="var(--teal-700)" stroke-width="1.8"/>
            <circle cx="24" cy="10" r="1.6" fill="var(--teal-500)"/>
            <circle cx="27" cy="16" r="1.2" fill="var(--teal-500)"/>
        </svg>""",
        "short": "Peradangan kronis pada kulit kepala yang ditandai dengan sisik berminyak dan kemerahan.",
        "deskripsi": (
            "Seborrheic dermatitis adalah peradangan kronis pada kulit kepala yang "
            "berkaitan dengan produksi minyak (sebum) berlebih dan pertumbuhan jamur "
            "Malassezia. Kondisi ini ditandai dengan munculnya sisik putih atau "
            "kekuningan, kulit kepala kemerahan, berminyak, serta terasa gatal. "
            "Gejalanya dapat kambuh secara berulang."
        ),
        "saran": [
            "Cuci rambut secara teratur untuk menjaga kebersihan kulit kepala",
            "Gunakan sampo antiketombe sesuai petunjuk penggunaan untuk membantu mengendalikan gejala",
            "Gunakan produk perawatan rambut yang lembut dan sesuai dengan kondisi kulit kepala",
            "Hindari penggunaan produk rambut yang terlalu berminyak",
            "Kelola stres karena dapat memicu kekambuhan dermatitis seboroik",
            "Konsultasikan dengan dokter apabila gejala tidak membaik atau semakin parah",
        ],
        "sumber": [
            ("DermNet NZ", "https://dermnetnz.org/topics/seborrhoeic-dermatitis"),
            ("Puskesmas Pelangan", "https://puskesmaspelangan-dikes.lombokbaratkab.go.id/artikel/seborrheic-dermatitis-penyakit-kulit-yang-umum-tapi-membandel/"),
        ],
    },
    "Psoriasis": {
        "icon": "🩹",
        "icon_svg": """<svg viewBox="0 0 32 32" width="30" height="30">
            <circle cx="16" cy="9" r="2.6" fill="var(--teal-700)"/>
            <circle cx="9" cy="16" r="2.6" fill="var(--teal-500)"/>
            <circle cx="23" cy="16" r="2.6" fill="var(--teal-500)"/>
            <circle cx="12.5" cy="23" r="2.6" fill="var(--teal-700)"/>
            <circle cx="19.5" cy="23" r="2.6" fill="var(--teal-700)"/>
        </svg>""",
        "short": "Penyakit autoimun yang ditandai dengan plak kemerahan dan sisik tebal pada kulit kepala.",
        "deskripsi": (
            "Psoriasis adalah penyakit kulit kronis yang berkaitan dengan gangguan "
            "pada sistem kekebalan tubuh. Faktor genetik serta pemicu seperti stres, "
            "infeksi, cedera kulit, atau penggunaan obat-obatan tertentu dapat "
            "meningkatkan risiko terjadinya atau memperburuk kekambuhan psoriasis. "
            "Kondisi ini ditandai dengan munculnya plak kemerahan yang tertutup sisik "
            "tebal berwarna putih atau keperakan pada kulit kepala serta sering "
            "disertai rasa gatal."
        ),
        "saran": [
            "Hindari menggaruk kulit kepala agar tidak memperburuk peradangan dan mengurangi risiko infeksi",
            "Jaga kebersihan kulit kepala dengan menggunakan sampo yang sesuai serta bilas rambut secara lembut. Hindari produk perawatan rambut yang mengandung bahan yang dapat mengiritasi kulit kepala",
            "Kelola stres dengan melakukan aktivitas yang menenangkan, seperti olahraga ringan, meditasi, atau hobi yang disukai",
            "Hindari faktor yang dapat memicu kekambuhan, seperti cuaca dingin dan kering, konsumsi alkohol, atau merokok",
            "Konsultasikan dengan dokter apabila gejala tidak membaik atau semakin parah",
        ],
        "sumber": [
            ("Halodoc", "https://www.halodoc.com/artikel/atasi-psoriasis-scalp-kulit-kepala-bebas-gatal?srsltid=AfmBOoq5c2fPbOu9tOGZiikCN8umQWMfDV4KOI--0RzqI1t5Lyim6405"),
        ],
    },
    "Folliculitis": {
        "icon": "🔴",
        "icon_svg": """<svg viewBox="0 0 32 32" width="30" height="30">
            <line x1="16" y1="5" x2="16" y2="19" stroke="var(--teal-700)" stroke-width="2.2" stroke-linecap="round"/>
            <circle cx="16" cy="24" r="3.4" fill="#D85A30"/>
        </svg>""",
        "short": "Peradangan pada folikel rambut yang ditandai dengan benjolan kecil akibat infeksi bakteri atau jamur.",
        "deskripsi": (
            "Folikulitis adalah peradangan pada folikel rambut yang umumnya "
            "disebabkan oleh infeksi bakteri atau jamur, meskipun juga dapat dipicu "
            "oleh iritasi maupun penyumbatan folikel rambut. Kondisi ini ditandai "
            "dengan munculnya benjolan kecil atau jerawat berwarna merah yang dapat "
            "berisi cairan atau nanah di sekitar folikel rambut pada kulit kepala, "
            "serta sering disertai rasa gatal, nyeri, atau sensasi terbakar."
        ),
        "saran": [
            "Jaga kebersihan kulit kepala dengan mencuci rambut secara teratur",
            "Segera bersihkan kulit kepala setelah berkeringat",
            "Kompres hangat pada area yang meradang untuk membantu meredakan peradangan",
            "Hindari menggaruk atau memencet benjolan agar tidak memperparah peradangan maupun meningkatkan risiko infeksi",
            "Hindari penggunaan topi atau helm yang terlalu ketat atau digunakan terlalu lama",
            "Konsultasikan dengan dokter apabila gejala tidak membaik atau semakin parah",
        ],
        "sumber": [
            ("Mayo Clinic", None),
            ("Medical News Today", None),
        ],
    },
    "Tinea Capitis": {
        "icon": "🍥",
        "icon_svg": """<svg viewBox="0 0 32 32" width="30" height="30">
            <circle cx="16" cy="16" r="9.5" fill="none" stroke="var(--teal-500)" stroke-width="1.8"/>
            <circle cx="16" cy="16" r="4.5" fill="none" stroke="var(--teal-700)" stroke-width="1.8"/>
        </svg>""",
        "short": "Infeksi jamur pada kulit kepala yang ditandai dengan bercak bersisik dan kerontokan rambut.",
        "deskripsi": (
            "Tinea capitis adalah infeksi jamur pada kulit kepala dan batang rambut "
            "yang disebabkan oleh jamur dermatofit. Penyakit ini dapat menular "
            "melalui kontak langsung dengan orang atau hewan yang terinfeksi maupun "
            "melalui benda yang terkontaminasi. Kondisi ini ditandai dengan "
            "munculnya bercak atau area pitak berwarna keabu-abuan yang bersisik, "
            "rambut yang rapuh dan mudah patah sehingga membentuk area kebotakan "
            "atau meninggalkan bintik-bintik hitam kecil pada kulit kepala. Gejala "
            "lain yang dapat muncul meliputi rasa gatal, kemerahan, serta pada "
            "kondisi yang lebih berat dapat terjadi benjolan yang meradang dan "
            "berisi nanah."
        ),
        "saran": [
            "Jaga kebersihan kulit kepala dan rambut dengan mencuci rambut secara teratur",
            "Hindari berbagi sisir, handuk, topi, atau aksesori rambut dengan orang lain untuk mencegah penyebaran infeksi",
            "Cuci handuk, sarung bantal, topi, dan aksesori rambut secara rutin",
            "Hindari menggaruk area yang terinfeksi agar tidak memperparah kondisi maupun menyebarkan infeksi",
            "Konsultasikan dengan dokter apabila gejala tidak membaik atau semakin parah",
        ],
        "sumber": [
            ("British Association of Dermatologists (BAD)", "https://www.bad.org.uk/pils/tinea-capitis"),
            ("Alodokter", "https://www.alodokter.com/tinea-capitis"),
        ],
    },
    "Normal / Sehat": {
        "icon": "✅",
        "icon_svg": """<svg viewBox="0 0 32 32" width="30" height="30">
            <path d="M16 5 L25 9 V16 C25 22 21 26 16 28 C11 26 7 22 7 16 V9 Z" fill="none" stroke="var(--teal-700)" stroke-width="1.8"/>
            <path d="M11 16 L15 20 L21 12" fill="none" stroke="var(--teal-500)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>""",
        "short": "Kondisi kulit kepala sehat tanpa tanda-tanda penyakit atau peradangan.",
        "deskripsi": (
            "Kulit kepala dalam kondisi normal dan sehat, tanpa tanda-tanda "
            "peradangan, infeksi, atau kerontokan rambut yang tidak wajar."
        ),
        "saran": [
            "Pertahankan pola hidup sehat",
            "Jaga kebersihan rambut dan kulit kepala secara rutin",
            "Gunakan produk perawatan rambut yang sesuai",
            "Lakukan pemeriksaan berkala sebagai langkah preventif",
        ],
        "sumber": [],
    },
}

APP_DIR = os.path.dirname(os.path.abspath(__file__))

@st.cache_data(show_spinner=False)
def load_image_b64(relative_path):
    """Membaca file gambar dari folder assets/ dan mengembalikannya sebagai base64."""
    path = os.path.join(APP_DIR, relative_path)
    try:
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    except FileNotFoundError:
        return None
MODEL_CANDIDATE_PATHS = [
    "best_model.pth", "model.pth", "model_vit.pth", "vit_model.pth", "scalpai_model.pth",
    os.path.join(APP_DIR, "best_model.pth"),
    os.path.join(APP_DIR, "model.pth"),
    os.path.join(APP_DIR, "model_vit.pth"),
]

# Kalau file model .pth tidak ditemukan di folder lokal (mis. waktu deploy ke
# Streamlit Cloud, karena file besar tidak diupload ke GitHub), unduh otomatis
# dari Hugging Face Hub sekali saja lalu simpan lokal untuk pemakaian berikutnya.
MODEL_DOWNLOAD_URL = "https://huggingface.co/allya12/scalpai-model/resolve/main/best_model.pth"

def download_model_if_needed():
    """Unduh model dari MODEL_DOWNLOAD_URL kalau belum ada salinan lokalnya sama sekali."""
    target = os.path.join(APP_DIR, "best_model.pth")
    if os.path.exists(target):
        return target
    if not MODEL_DOWNLOAD_URL:
        return None
    try:
        import urllib.request
        with st.spinner("Mengunduh model AI dari server (sekali saja, ±340MB, mohon tunggu)..."):
            urllib.request.urlretrieve(MODEL_DOWNLOAD_URL, target)
        return target if os.path.exists(target) else None
    except Exception as e:
        st.session_state["_model_download_error"] = str(e)
        return None

# ============================================================
# CSS - meniru tampilan mockup (tema teal)
# ============================================================
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {background: transparent;}

    html, body, [class*="css"] { font-family: 'Segoe UI', 'Inter', sans-serif; }

    :root{
        --teal-900:#0f4c4a;
        --teal-800:#0f766e;
        --teal-700:#0d9488;
        --teal-500:#14b8a6;
        --teal-100:#ccfbf1;
        --bg:#f4fbfa;
    }

    .stApp { background-color: var(--bg); }

    .block-container { padding-top: 1.5rem; max-width: 1200px; }

    /* Top nav bar */
    .topnav {
        display:flex; align-items:center; justify-content:space-between;
        background:white; padding:14px 26px; border-radius:16px;
        box-shadow:0 2px 10px rgba(15,118,110,0.08); margin-bottom:22px;
    }
    .brand { display:flex; align-items:center; gap:10px; }
    .brand-icon {
        width:40px; height:40px; border-radius:50%;
        background:linear-gradient(135deg,var(--teal-500),var(--teal-800));
        display:flex; align-items:center; justify-content:center;
        color:white; font-size:20px; font-weight:700;
    }
    .brand-title { font-size:19px; font-weight:800; color:var(--teal-900); line-height:1.1;}
    .brand-sub { font-size:11px; color:#5c8a86; }

    /* Hero */
    .hero-badge { color: var(--teal-700); font-weight:700; font-size:15px; }
    .hero-title { font-size:38px; font-weight:800; color:var(--teal-900); line-height:1.15; margin:2px 0 14px 0;}
    .hero-title span { color: var(--teal-500); }
    .hero-text { color:#4b6a67; font-size:15px; line-height:1.6; margin-bottom:18px;}

    /* Cards */
    .card {
        background:white; border-radius:16px; padding:20px 22px;
        box-shadow:0 2px 10px rgba(15,118,110,0.07); height:100%;
        border: 1px solid #eef6f5;
    }
    .card h4 { color:var(--teal-900); margin-top:0; margin-bottom:10px; font-size:16px;}
    .stat-card {
        background:white; border-radius:14px; padding:16px 20px;
        box-shadow:0 2px 10px rgba(15,118,110,0.07); text-align:left;
        border: 1px solid #eef6f5; margin-bottom:12px;
    }
    .stat-num { font-size:26px; font-weight:800; color:var(--teal-900);}
    .stat-label { font-size:12px; color:#5c8a86; }

    .step-circle {
        width:46px; height:46px; border-radius:50%; background:var(--teal-100);
        display:flex; align-items:center; justify-content:center; font-size:20px;
        color:var(--teal-800); margin:0 auto 6px auto;
    }
    .step-title { text-align:center; font-weight:700; color:var(--teal-900); font-size:13px;}
    .step-sub { text-align:center; color:#7a9c99; font-size:11px; }

    .disclaimer {
        background:#f0faf9; border:1px solid var(--teal-100); border-radius:12px;
        padding:12px 16px; color:#356b67; font-size:12.5px; margin-top:10px;
    }

    .upload-card {
        background:white; border-radius:16px; padding:26px 18px; text-align:center;
        box-shadow:0 2px 10px rgba(15,118,110,0.07); border:1.5px dashed #b9e2df;
        height:100%;
    }
    .upload-icon { font-size:34px; color:var(--teal-700); }
    .upload-title { font-weight:700; color:var(--teal-900); margin-top:8px; font-size:15px;}
    .upload-sub { color:#7a9c99; font-size:12px; margin-top:4px; }

    .guide-item { display:flex; gap:8px; align-items:flex-start; margin-bottom:12px; font-size:13px; color:#365856;}

    .result-title { color:var(--teal-800); font-weight:800; font-size:24px; margin:4px 0 6px 0;}
    .confidence-num { font-size:30px; font-weight:800; color:var(--teal-900);}

    .prob-row { display:flex; align-items:center; gap:8px; font-size:12.5px; margin-bottom:8px; color:#365856;}
    .prob-name { width:130px; flex-shrink:0; }
    .prob-bar-bg { flex:1; background:#eef6f5; border-radius:6px; height:8px; overflow:hidden;}
    .prob-bar-fg { background:var(--teal-500); height:8px; border-radius:6px; }
    .prob-val { width:44px; text-align:right; color:#5c8a86; }

    .disease-card {
        background:white; border-radius:16px; padding:18px; box-shadow:0 2px 10px rgba(15,118,110,0.07);
        border: 1px solid #eef6f5; margin-bottom:16px; height:100%;
    }
    .disease-row { display:flex; align-items:flex-start; gap:14px; margin-bottom:14px; }
    .disease-icon {
        width:56px; height:56px; min-width:56px; border-radius:50%; background:var(--teal-100);
        display:flex; align-items:center; justify-content:center; font-size:22px;
    }
    .disease-name { font-weight:700; color:var(--teal-900); font-size:15px; margin-bottom:6px;}
    .disease-desc { color:#5c8a86; font-size:12.5px; line-height:1.5; margin-bottom:0; min-height:55px;}

    div.stButton > button {
        border-radius:10px; font-weight:600; padding:8px 18px;
    }
    div.stButton > button[kind="primary"] {
        background:linear-gradient(135deg,var(--teal-700),var(--teal-500));
        border:none; color:white;
    }
    div.stButton > button[kind="secondary"] { border-color:#d7ece9; color:#365856;}

    .cta-btn button {
        width:100%; background:linear-gradient(135deg,var(--teal-700),var(--teal-500)) !important;
        color:white !important; border:none !important; font-size:15px !important; padding:12px !important;
    }

    /* ---- Native st.container(border=True) dijadikan tampilan "card" ---- */
    div[data-testid="stVerticalBlockBorderWrapper"]:has(div[data-testid="stVerticalBlock"]) {
        background:white; border-radius:16px !important; border:1px solid #eef6f5 !important;
        box-shadow:0 2px 10px rgba(15,118,110,0.07);
    }
    div[data-testid="stVerticalBlockBorderWrapper"] > div { border-radius:16px; }

    /* ---- Card dalam satu baris columns otomatis sama tinggi (rata bawah) ---- */
    /* Catatan: HANYA ubah align-items, JANGAN ubah display/width supaya rasio lebar
       kolom (mis. st.columns([2.2, 3])) tetap dihormati seperti bawaan Streamlit. */
    div[data-testid="stHorizontalBlock"] { align-items:stretch !important; }
    div[data-testid="stColumn"] { display:flex !important; flex-direction:column !important; }
    div[data-testid="stColumn"] > div { flex:1; display:flex; flex-direction:column; }
    div[data-testid="stColumn"] div[data-testid="stVerticalBlock"] { flex:1; display:flex; flex-direction:column; }
    div[data-testid="stColumn"] div[data-testid="stVerticalBlockBorderWrapper"] { flex:1; display:flex; flex-direction:column; }
    div[data-testid="stColumn"] div[data-testid="stVerticalBlockBorderWrapper"] > div { flex:1; display:flex; flex-direction:column; }

    /* Container khusus upload (garis putus-putus, tengah) */
    .upload-box div[data-testid="stVerticalBlockBorderWrapper"] {
        border:1.5px dashed #b9e2df !important; text-align:center;
    }

    /* Container khusus kartu penyakit (tinggi seragam) */
    .disease-box div[data-testid="stVerticalBlockBorderWrapper"] { min-height:230px; }

    /* ---- Sidebar ---- */
    section[data-testid="stSidebar"] {
        background:white; border-right:1px solid #eef6f5;
    }
    section[data-testid="stSidebar"] .stMarkdown p { color:#4b6a67; font-size:13px; }
    section[data-testid="stSidebar"] h3 { color:var(--teal-900); }

    /* ---- Alert boxes (st.success/warning/info/error) - lebih rapi & konsisten ---- */
    div[data-testid="stAlert"] {
        border-radius:12px !important; font-size:13px; padding:10px 14px;
        box-shadow:0 1px 4px rgba(15,118,110,0.06);
    }
    /* ---- Tabs (Upload Gambar / Kamera) - tema teal, bukan merah default ---- */
    .stTabs [data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid #eef6f5; }
    .stTabs [data-baseweb="tab"] {
        font-size:14px; font-weight:600; color:#7a9c99; padding:8px 4px;
    }
    .stTabs [aria-selected="true"] { color: var(--teal-700) !important; }
    .stTabs [data-baseweb="tab-highlight"] { background-color: var(--teal-500) !important; height:3px; }
    .stTabs [data-baseweb="tab-border"] { background-color: transparent !important; }

    /* Uploader & camera widget - sudut lebih rapi menyatu dengan card */
    div[data-testid="stFileUploaderDropzone"] {
        border-radius:12px !important; background:#f7fdfc !important; border:1.5px dashed #b9e2df !important;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# STATE
# ============================================================
if "page" not in st.session_state:
    st.session_state.page = "beranda"
if "show_result" not in st.session_state:
    st.session_state.show_result = False
if "uploaded_image" not in st.session_state:
    st.session_state.uploaded_image = None
if "image_source" not in st.session_state:
    st.session_state.image_source = None
if "result" not in st.session_state:
    st.session_state.result = None
if "detail_disease" not in st.session_state:
    st.session_state.detail_disease = None

def go(page, reset_result=False):
    st.session_state.page = page
    if reset_result:
        st.session_state.show_result = False
    st.rerun()

# ============================================================
# MODEL (PyTorch ViT-B/16) - dimuat sekali & di-cache
# ============================================================
@st.cache_resource(show_spinner=False)
def load_model(model_bytes=None):
    """
    Memuat model ViT-B/16 PyTorch dengan 6 kelas output secara otomatis dari
    file .pth di folder yang sama dengan app.py (lihat MODEL_CANDIDATE_PATHS).
    Mendeteksi otomatis apakah checkpoint berasal dari torchvision atau timm,
    lalu memverifikasi bahwa mayoritas bobot benar-benar termuat (bukan cuma
    "berhasil" tapi diam-diam sebagian besar layer di-skip).
    Jika gagal/tidak cocok, mengembalikan None (mode demo) dan mencatat
    diagnosisnya di session_state["_model_diag"] untuk ditampilkan ke pengguna.
    """
    diag = {"path": None, "arch": None, "matched": 0, "total": 0, "missing": 0, "unexpected": 0, "ok": False}
    try:
        import torch
        import torch.nn as nn

        # ---- 1. Ambil state_dict mentah dari file / upload ----
        found_path = None
        if model_bytes is not None:
            raw = torch.load(io.BytesIO(model_bytes), map_location="cpu")
        else:
            for p in MODEL_CANDIDATE_PATHS:
                if os.path.exists(p):
                    found_path = p
                    break
            if found_path is None:
                import glob
                candidates = sorted(glob.glob(os.path.join(APP_DIR, "*.pth")) + glob.glob(os.path.join(APP_DIR, "*.pt")))
                if candidates:
                    found_path = candidates[0]
            if found_path is None:
                # Fallback terakhir: coba unduh dari Hugging Face Hub (mis. saat
                # dijalankan di Streamlit Cloud dan file .pth tidak ada di repo GitHub).
                found_path = download_model_if_needed()
            if found_path is None:
                st.session_state["_model_diag"] = diag
                return None
            raw = torch.load(found_path, map_location="cpu")

        diag["path"] = found_path

        # Dukung checkpoint yang dibungkus dict (mis. {"state_dict": ...} atau {"model": ...})
        if isinstance(raw, dict) and "state_dict" in raw:
            raw = raw["state_dict"]
        elif isinstance(raw, dict) and "model" in raw and not any(
            k.startswith(("conv", "encoder", "heads", "blocks", "patch_embed", "cls_token")) for k in raw.keys()
        ):
            raw = raw["model"]

        raw = {(k[7:] if k.startswith("module.") else k): v for k, v in raw.items()}
        keys = list(raw.keys())

        # ---- 2. Deteksi arsitektur dari pola nama layer ----
        is_timm = any(k.startswith(("blocks.", "patch_embed.", "cls_token", "norm.")) for k in keys)
        is_torchvision = any(k.startswith(("encoder.layers", "conv_proj", "heads.", "class_token")) for k in keys)

        model = None
        if is_timm and not is_torchvision:
            diag["arch"] = "timm (vit_base_patch16_224)"
            import timm
            model = timm.create_model("vit_base_patch16_224", pretrained=False, num_classes=len(CLASSES))
        else:
            diag["arch"] = "torchvision (vit_b_16)"
            from torchvision.models import vit_b_16
            model = vit_b_16(weights=None)
            in_features = model.heads.head.in_features
            # Checkpoint kamu punya "heads.head.1.weight" -> head aslinya adalah
            # nn.Sequential(Dropout, Linear), bukan Linear polos. Samakan strukturnya
            # supaya bobot linear classifier (penentu 6 kelas) benar-benar termuat.
            model.heads.head = nn.Sequential(nn.Dropout(p=0.0), nn.Linear(in_features, len(CLASSES)))

        # ---- 3. Muat & verifikasi kecocokan bobot ----
        total = len(model.state_dict())
        result = model.load_state_dict(raw, strict=False)
        missing = len(result.missing_keys)
        unexpected = len(result.unexpected_keys)
        matched = total - missing

        diag.update({"matched": matched, "total": total, "missing": missing, "unexpected": unexpected})

        # Kalau lebih dari 30% layer tidak termuat, anggap arsitektur tidak cocok —
        # daripada diam-diam kasih prediksi ngasal, lebih baik jatuh ke mode demo.
        if total > 0 and missing / total > 0.3:
            diag["ok"] = False
            st.session_state["_model_diag"] = diag
            return None

        model.eval()
        diag["ok"] = True
        st.session_state["_model_diag"] = diag
        return model
    except Exception as e:
        st.session_state["_model_error"] = str(e)
        st.session_state["_model_diag"] = diag
        return None


def preprocess_image(pil_image):
    import torch
    from torchvision import transforms
    tfm = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])
    return tfm(pil_image.convert("RGB")).unsqueeze(0)


def predict(pil_image, model_bytes=None):
    """Mengembalikan (label_prediksi, confidence, dict_semua_probabilitas)."""
    model = load_model(model_bytes)

    if model is not None:
        try:
            import torch
            x = preprocess_image(pil_image)
            with torch.no_grad():
                logits = model(x)
                probs = torch.softmax(logits, dim=1).squeeze(0).cpu().numpy()
            probs_dict = {CLASSES[i]: float(probs[i]) for i in range(len(CLASSES))}
            label = max(probs_dict, key=probs_dict.get)
            return label, probs_dict[label], probs_dict, True
        except Exception as e:
            st.session_state["_model_error"] = str(e)

    # ---- Mode demo (fallback) jika model belum tersedia ----
    img_bytes = pil_image.convert("RGB").resize((32, 32)).tobytes()
    seed = int(hashlib.md5(img_bytes).hexdigest(), 16) % (2**32)
    rng = np.random.default_rng(seed)
    raw = rng.dirichlet(np.array([6, 1, 1, 1, 1, 1]))
    probs_dict = {CLASSES[i]: float(raw[i]) for i in range(len(CLASSES))}
    label = max(probs_dict, key=probs_dict.get)
    return label, probs_dict[label], probs_dict, False


# ============================================================
# MUAT MODEL SECARA OTOMATIS (tanpa panel/tanya ke user)
# ============================================================
# Cukup taruh file model.pth di folder yang sama dengan app.py — tidak perlu
# upload manual apa pun. Jika tidak ditemukan, aplikasi otomatis jalan di
# mode demo tanpa menampilkan panel/peringatan yang mengganggu.
_model = load_model()
st.session_state["_model_ready"] = _model is not None


# ============================================================
# TOP NAVIGATION
# ============================================================
nav_l, nav_r = st.columns([2.2, 3])
with nav_l:
    st.markdown("""
    <div class="brand">
        <div>
            <div class="brand-title">ScalpAI</div>
            <div class="brand-sub">AI Hair &amp; Scalp Analyzer</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
with nav_r:
    b1, b2, b3 = st.columns(3)
    with b1:
        if st.button("🏠 Beranda", use_container_width=True,
                      type="primary" if st.session_state.page == "beranda" else "secondary"):
            go("beranda")
    with b2:
        if st.button("📷 Identifikasi", use_container_width=True,
                      type="primary" if st.session_state.page == "identifikasi" else "secondary"):
            go("identifikasi")
    with b3:
        if st.button("📖 Informasi Penyakit", use_container_width=True,
                      type="primary" if st.session_state.page == "informasi" else "secondary"):
            go("informasi")

st.markdown("<div style='margin-bottom:6px'></div>", unsafe_allow_html=True)

# ============================================================
# HALAMAN 1: BERANDA
# ============================================================
def render_beranda():
    col1, col2 = st.columns([1.3, 1])
    with col1:
        st.markdown('<div class="hero-badge">Identifikasi Penyakit</div>', unsafe_allow_html=True)
        st.markdown('<div class="hero-title">Rambut &amp; <span>Kulit Kepala</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="hero-badge" style="font-size:14px;color:#4b6a67;font-weight:600;">Menggunakan Vision Transformer (ViT)</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="hero-text">
        ScalpAI menggunakan teknologi AI untuk membantu mengidentifikasi penyakit
        rambut dan kulit kepala secara cepat dan mudah. Hasil identifikasi merupakan
        prediksi berbasis AI dan bukan diagnosis medis.
        </div>
        """, unsafe_allow_html=True)
        if st.button("Mulai Identifikasi  →", type="primary"):
            go("identifikasi", reset_result=True)

    with col2:
        hero_img_b64 = load_image_b64("assets/hero_person.png")
        if hero_img_b64:
            st.markdown(f"""
            <div style="text-align:center;">
                <img src="data:image/png;base64,{hero_img_b64}"
                     style="width:100%; max-width:420px; border-radius:20px; object-fit:cover;" />
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown('<div style="text-align:center; font-size:90px;">🔬</div>', unsafe_allow_html=True)

    st.write("")
    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            steps = [("📷", "Unggah Gambar", "Masukkan foto rambut atau kulit kepala"),
                     ("🧠", "Identifikasi Penyakit", "Model AI menganalisis citra yang diunggah"),
                     ("📄", "Hasil Klasifikasi", "Sistem menampilkan hasil identifikasi")]
            steps_html = "".join(
                f'<div style="flex:1;text-align:center;">'
                f'<div class="step-circle">{icon}</div>'
                f'<div class="step-title">{title}</div>'
                f'<div class="step-sub">{sub}</div>'
                f'</div>'
                for icon, title, sub in steps
            )
            card_html = (
                '<h4 style="color:var(--teal-900);margin-top:0;">⚙️ Cara Kerja</h4>'
                '<div style="min-height:190px; display:flex; align-items:center;">'
                f'<div style="display:flex; width:100%; gap:6px;">{steps_html}</div>'
                '</div>'
            )
            st.markdown(card_html, unsafe_allow_html=True)

    with c2:
        with st.container(border=True):
            st.markdown("""
            <h4 style="color:var(--teal-900);margin-top:0;">ℹ️ Mengapa Identifikasi Dini Penting?</h4>
            <div style="min-height:190px; display:flex; align-items:center;">
            <p style="font-size:13px;color:#4b6a67;line-height:1.6;margin:0;">
            Banyak penyakit rambut dan kulit kepala memiliki gejala yang mirip pada
            tahap awal, sehingga sering tidak disadari oleh pengguna.<br><br>
            Identifikasi dini dapat membantu pengguna memperoleh informasi awal
            mengenai kondisi yang dialami sehingga dapat mengambil langkah
            penanganan yang lebih tepat.
            </p>
            </div>
            """, unsafe_allow_html=True)

    with c3:
        with st.container(border=True):
            st.markdown("""
            <h4 style="color:var(--teal-900);margin-top:0;">🎯 Tujuan Sistem</h4>
            <div style="min-height:190px; display:flex; align-items:center;">
            <p style="font-size:13px;color:#4b6a67;line-height:1.9;margin:0;">
            ✅ Membantu identifikasi awal penyakit rambut dan kulit kepala<br>
            ✅ Menyediakan informasi penyakit berdasarkan hasil analisis AI<br>
            ✅ Menjadi media edukasi bagi pengguna
            </p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("""
    <div class="disclaimer">
    ℹ️ <b>Disclaimer:</b> Hasil identifikasi tidak menggantikan diagnosis dokter.
    Segera konsultasikan dengan tenaga medis profesional untuk penanganan yang tepat.
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# HALAMAN 2: IDENTIFIKASI (sebelum & sesudah)
# ============================================================
def render_identifikasi():
    st.markdown('<h2 style="color:#0f4c4a;">Identifikasi Penyakit Rambut &amp; Kulit Kepala</h2>', unsafe_allow_html=True)
    st.markdown('<div style="color:#5c8a86;margin-bottom:18px;">Unggah gambar atau ambil foto untuk memulai identifikasi.</div>', unsafe_allow_html=True)

    if not st.session_state.show_result:
        col1, col2 = st.columns([2, 1])

        with col1:
            with st.container(border=True):
                st.markdown('<h4 style="color:var(--teal-900);margin-top:0;margin-bottom:12px;">🖼️ Pilih Sumber Gambar</h4>', unsafe_allow_html=True)
                tab_upload, tab_cam = st.tabs(["📁  Upload Gambar", "📷  Kamera"])

                with tab_upload:
                    st.caption("Format: JPG, JPEG, PNG · Maks. 10MB")
                    up = st.file_uploader(
                        "Klik atau seret gambar ke sini",
                        type=["jpg", "jpeg", "png"],
                        label_visibility="collapsed",
                        key="uploader_file",
                    )
                    if up is not None:
                        st.session_state.uploaded_image = Image.open(up)
                        st.session_state.image_source = "upload"

                with tab_cam:
                    st.caption("Pastikan browser mengizinkan akses kamera. Posisikan kulit kepala di tengah bingkai.")
                    cam = st.camera_input("Ambil foto", label_visibility="collapsed", key="uploader_cam")
                    if cam is not None:
                        st.session_state.uploaded_image = Image.open(cam)
                        st.session_state.image_source = "camera"

                if st.session_state.uploaded_image is not None:
                    st.divider()
                    pv1, pv2 = st.columns([1, 2])
                    with pv1:
                        st.image(st.session_state.uploaded_image, caption="Pratinjau gambar", use_container_width=True)
                    with pv2:
                        st.markdown(
                            '<div style="margin-top:30px;color:#5c8a86;font-size:13px;">'
                            '✅ Gambar siap dianalisis. Klik tombol <b>Identifikasi Penyakit</b> di bawah, '
                            'atau ganti gambar lewat tab di atas.</div>',
                            unsafe_allow_html=True,
                        )

        with col2:
            with st.container(border=True):
                st.markdown("""
                <h4 style="color:var(--teal-900);margin-top:0;">📋 Panduan Pengambilan Gambar</h4>
                <div class="guide-item">📷 Pastikan area kulit kepala terlihat jelas.</div>
                <div class="guide-item">💡 Gunakan pencahayaan yang cukup.</div>
                <div class="guide-item">🔍 Pastikan gambar tidak buram.</div>
                <div class="guide-item">🎯 Fokuskan kamera pada area yang akan diidentifikasi.</div>
                <div class="guide-item">🚫 Jangan menggunakan filter atau mengedit gambar.</div>
                """, unsafe_allow_html=True)

        st.write("")
        st.markdown('<div class="cta-btn">', unsafe_allow_html=True)
        clicked = st.button("🔍  Identifikasi Penyakit", type="primary", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

        if clicked:
            if st.session_state.uploaded_image is None:
                st.error("Silakan unggah gambar atau ambil foto terlebih dahulu.")
            else:
                with st.spinner("Menganalisis gambar dengan model ViT-B/16..."):
                    t0 = time.perf_counter()
                    label, conf, probs, is_real = predict(st.session_state.uploaded_image)
                    inference_time = time.perf_counter() - t0
                    st.session_state.result = {
                        "label": label, "conf": conf, "probs": probs, "is_real": is_real,
                        "inference_time": inference_time,
                    }
                    st.session_state.show_result = True
                st.rerun()

        st.markdown("""
        <div class="disclaimer">
        ℹ️ <b>Disclaimer:</b> Hasil identifikasi tidak menggantikan diagnosis dokter.
        Segera konsultasikan dengan tenaga medis profesional.
        </div>
        """, unsafe_allow_html=True)

    else:
        render_hasil()


def render_hasil():
    res = st.session_state.result
    if res is None:
        st.session_state.show_result = False
        st.rerun()
        return

    if not res["is_real"]:
        diag = st.session_state.get("_model_diag", {})
        if diag.get("path") and not diag.get("ok") and diag.get("total"):
            pct = round(100 * diag["matched"] / diag["total"]) if diag["total"] else 0
            st.warning(
                f"⚠️ File model `{os.path.basename(diag['path'])}` ditemukan, tapi arsitekturnya "
                f"kemungkinan **tidak cocok** dengan kode ini — hanya {diag['matched']}/{diag['total']} "
                f"({pct}%) layer yang berhasil termuat (terdeteksi sebagai {diag.get('arch','?')}). "
                f"Hasil di bawah ini simulasi (mode demo), bukan prediksi model asli. "
                f"Beri tahu saya arsitektur/kode training model kamu supaya bisa saya sesuaikan."
            )
        else:
            st.info("🧪 Mode Demo aktif — hasil di bawah ini simulasi karena bobot model (.pth) belum ditemukan/dimuat. Taruh file model di folder yang sama dengan app.py untuk hasil sebenarnya.")

    col1, col2, col3 = st.columns([1, 1.1, 1.3])

    with col1:
        with st.container(border=True):
            st.markdown('**Gambar yang Dianalisis**')
            st.image(st.session_state.uploaded_image, use_container_width=True)

    with col2:
        conf_pct = res["conf"] * 100
        st.markdown(f"""
        <div class="card">
            <div style="color:#5c8a86;font-size:13px;">Hasil Identifikasi</div>
            <div class="result-title">{res['label']}</div>
            <div style="color:#5c8a86;font-size:12px;margin-top:10px;">Confidence Score</div>
            <div class="confidence-num">{conf_pct:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
        st.progress(min(int(conf_pct), 100))
        inf_time = res.get("inference_time")
        if inf_time is not None:
            st.caption(f"⏱️ Waktu inferensi: {inf_time*1000:.0f} ms ({inf_time:.2f} detik)")

    with col3:
        st.markdown('<div class="card"><b>Probabilitas Setiap Kelas</b><div style="margin-top:10px;">', unsafe_allow_html=True)
        sorted_probs = sorted(res["probs"].items(), key=lambda x: x[1], reverse=True)
        rows_html = ""
        for name, p in sorted_probs:
            pct = p * 100
            rows_html += f"""
            <div class="prob-row">
                <div class="prob-name">{name}</div>
                <div class="prob-bar-bg"><div class="prob-bar-fg" style="width:{pct:.1f}%;"></div></div>
                <div class="prob-val">{pct:.1f}%</div>
            </div>
            """
        st.markdown(rows_html + "</div></div>", unsafe_allow_html=True)

    info = DISEASE_INFO.get(res["label"], {})
    d1, d2 = st.columns(2)
    with d1:
        st.markdown(f"""
        <div class="card">
            <h4>📄 Deskripsi</h4>
            <p style="font-size:13px;color:#4b6a67;line-height:1.6;">{info.get('deskripsi','-')}</p>
        </div>
        """, unsafe_allow_html=True)
    with d2:
        saran_html = "".join([f"<li>{s}</li>" for s in info.get("saran", [])])
        st.markdown(f"""
        <div class="card">
            <h4>🛡️ Saran Penanganan</h4>
            <ul style="font-size:13px;color:#4b6a67;line-height:1.7;padding-left:18px;">{saran_html}</ul>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    u1, u2 = st.columns([1, 3])
    with u1:
        if st.button("🔄  Update", type="primary", use_container_width=True):
            st.session_state.show_result = False
            st.session_state.uploaded_image = None
            st.session_state.image_source = None
            st.session_state.result = None
            st.rerun()

    st.markdown("""
    <div class="disclaimer">
    ℹ️ <b>Disclaimer:</b> Hasil identifikasi tidak menggantikan diagnosis dokter.
    Segera konsultasikan dengan tenaga medis profesional untuk penanganan yang tepat.
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# HALAMAN 4: INFORMASI PENYAKIT
# ============================================================
def render_informasi():
    st.markdown("""
    <div style="position:relative;">
        <svg style="position:absolute; left:-6px; top:-14px;" width="22" height="22" viewBox="0 0 22 22">
            <path d="M11 0 L13 9 L22 11 L13 13 L11 22 L9 13 L0 11 L9 9 Z" fill="var(--teal-500)" opacity="0.55"/>
        </svg>
        <svg style="position:absolute; right:0; top:-6px;" width="70" height="34" viewBox="0 0 70 34">
            <circle cx="4" cy="4" r="1.6" fill="var(--teal-500)" opacity="0.4"/><circle cx="16" cy="4" r="1.6" fill="var(--teal-500)" opacity="0.4"/><circle cx="28" cy="4" r="1.6" fill="var(--teal-500)" opacity="0.4"/><circle cx="40" cy="4" r="1.6" fill="var(--teal-500)" opacity="0.4"/>
            <circle cx="4" cy="16" r="1.6" fill="var(--teal-500)" opacity="0.4"/><circle cx="16" cy="16" r="1.6" fill="var(--teal-500)" opacity="0.4"/><circle cx="28" cy="16" r="1.6" fill="var(--teal-500)" opacity="0.4"/><circle cx="40" cy="16" r="1.6" fill="var(--teal-500)" opacity="0.4"/>
            <circle cx="4" cy="28" r="1.6" fill="var(--teal-500)" opacity="0.4"/><circle cx="16" cy="28" r="1.6" fill="var(--teal-500)" opacity="0.4"/><circle cx="28" cy="28" r="1.6" fill="var(--teal-500)" opacity="0.4"/><circle cx="40" cy="28" r="1.6" fill="var(--teal-500)" opacity="0.4"/>
        </svg>
        <h2 style="color:#0f4c4a;margin-top:0;">Informasi Penyakit Rambut dan Kulit Kepala</h2>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('<div style="color:#5c8a86;margin-bottom:18px;">Pelajari informasi mengenai berbagai penyakit rambut dan kulit kepala yang dapat diidentifikasi oleh ScalpAI.</div>', unsafe_allow_html=True)

    names = list(DISEASE_INFO.keys())
    for row_start in range(0, len(names), 3):
        cols = st.columns(3)
        for col, name in zip(cols, names[row_start:row_start + 3]):
            info = DISEASE_INFO[name]
            with col:
              st.markdown('<div class="disease-box">', unsafe_allow_html=True)
              with st.container(border=True):
                st.markdown(f"""
                <div class="disease-row">
                    <div class="disease-icon">{info['icon_svg']}</div>
                    <div>
                        <div class="disease-name">{name}</div>
                        <div class="disease-desc">{info['short']}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                if st.button("Lihat Detail →", key=f"detail_{name}", use_container_width=True):
                    st.session_state.detail_disease = name
                    st.rerun()
              st.markdown('</div>', unsafe_allow_html=True)

    if st.session_state.detail_disease:
        name = st.session_state.detail_disease
        info = DISEASE_INFO[name]

        def _dialog_content():
            st.markdown(f"### {info['icon']} {name}")
            st.write(info["deskripsi"])
            st.markdown("**Saran Penanganan:**")
            for s in info["saran"]:
                st.markdown(f"- {s}")
            sumber = info.get("sumber", [])
            if sumber:
                st.markdown("**Sumber:**")
                for label, url in sumber:
                    st.markdown(f"- [{label}]({url})" if url else f"- {label}")

        if hasattr(st, "dialog"):
            @st.dialog(name)
            def _show():
                st.write(info["deskripsi"])
                st.markdown("**Saran Penanganan:**")
                for s in info["saran"]:
                    st.markdown(f"- {s}")
                sumber = info.get("sumber", [])
                if sumber:
                    st.markdown("**Sumber:**")
                    for label, url in sumber:
                        st.markdown(f"- [{label}]({url})" if url else f"- {label}")
                if st.button("Tutup"):
                    st.session_state.detail_disease = None
                    st.rerun()
            _show()
        else:
            with st.expander(f"Detail: {name}", expanded=True):
                _dialog_content()
                if st.button("Tutup detail"):
                    st.session_state.detail_disease = None
                    st.rerun()

    st.markdown("""
    <div class="disclaimer" style="position:relative; overflow:hidden;">
    ℹ️ Informasi yang disajikan hanya untuk tujuan edukasi dan tidak menggantikan diagnosis medis.
    Untuk diagnosis dan penanganan yang tepat, konsultasikan dengan dokter.
    <svg style="position:absolute; right:14px; bottom:6px; opacity:0.5;" width="34" height="34" viewBox="0 0 34 34">
        <path d="M17 3 L28 7 V16 C28 23 23 28 17 31 C11 28 6 23 6 16 V7 Z" fill="none" stroke="var(--teal-500)" stroke-width="1.6"/>
        <line x1="17" y1="13" x2="17" y2="21" stroke="var(--teal-500)" stroke-width="1.6" stroke-linecap="round"/>
        <line x1="13" y1="17" x2="21" y2="17" stroke="var(--teal-500)" stroke-width="1.6" stroke-linecap="round"/>
    </svg>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# ROUTER
# ============================================================
if st.session_state.page == "beranda":
    render_beranda()
elif st.session_state.page == "identifikasi":
    render_identifikasi()
elif st.session_state.page == "informasi":
    render_informasi()
