importimport json
import os
import re
from datetime import date
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# --- PUSLAPIO NUSTATYMAI ---
st.set_page_config(
    page_title="Dirbtuvių Sportas",
    page_icon="💪",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# --- MOBILUS CSS (STAMBŪS MYGTUKAI, RAUDONAS UŽDARYMAS, ŽALIAS IŠSAUGOJIMAS) ---
st.markdown(
    """
    <style>
      .block-container {
        padding-top: 0.9rem !important;
        padding-bottom: 2.5rem !important;
        padding-left: 0.85rem !important;
        padding-right: 0.85rem !important;
        max-width: 520px !important;
      }

      /* Stambūs mygtukai nykščiui (kaip suvestinėje) */
      div.stButton > button {
        min-height: 68px !important;
        font-size: 1.02rem !important;
        font-weight: 700 !important;
        border-radius: 12px !important;
        padding: 0.65rem 0.9rem !important;
        border: 1px solid #475569 !important;
        background-color: #1E293B !important;
        color: #F8FAFC !important;
        line-height: 1.3 !important;
      }
      div.stButton > button:hover {
        border-color: #F59E0B !important;
      }

      /* Šiandienos treniruotės ir AI mygtuko išskyrimas */
      div[class*="st-key-menu_today_"] button,
      div[class*="st-key-btn_ai"] button {
        border: 2px solid #F59E0B !important;
        background-color: #292524 !important;
        color: #FEF3C7 !important;
      }

      /* Mitybos pagrindinis mygtukas */
      div[class*="st-key-menu_food"] button {
        border: 2px solid #38BDF8 !important;
        background-color: #0F172A !important;
      }

      /* Raudonas uždarymo / grįžimo mygtukas */
      div[class*="st-key-btn_close"] button {
        background-color: #DC2626 !important;
        border: 1px solid #EF4444 !important;
        color: #FFFFFF !important;
        min-height: 54px !important;
      }

      /* Žalias išsaugojimo arba atlikto pratimo mygtukas */
      div[class*="st-key-btn_save"] button,
      div[class*="st-key-ex_done_"] button {
        background-color: #16A34A !important;
        border: 1px solid #22C55E !important;
        color: #FFFFFF !important;
      }

      /* Mažas trynimo mygtukas mitybos sąraše */
      div[class*="st-key-del_meal_"] button {
        min-height: 40px !important;
        padding: 0.2rem 0.5rem !important;
        background-color: #7F1D1D !important;
        border: 1px solid #EF4444 !important;
        font-size: 0.9rem !important;
      }

      /* Greito maisto mygtukai */
      div[class*="st-key-quick_meal_"] button {
        min-height: 62px !important;
        font-size: 0.9rem !important;
        padding: 0.45rem 0.6rem !important;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- PRADINIAI TIKSLAI (187 cm, 98 kg, 40 m.) ---
DEFAULT_KCAL = 2300
DEFAULT_PROTEIN = 160

# --- 4 DIENŲ PLANAS (Pr–An, Kt–Pn) ---
DAYS_INFO = [
    ("Pr", "Pirmadienis • VIRŠUS A", 0),
    ("An", "Antradienis • APAČIA A + KORPUSAS", 1),
    ("Kt", "Ketvirtadienis • VIRŠUS B", 3),
    ("Pn", "Penktadienis • APAČIA B + KORPUSAS", 4),
]

PLANS = {
    "Tausojantis": {
        "Pr": [
            ("Pečių ir riešų apšilimas (3 min)", "Lėti sukimai be jokio staigaus tempimo."),
            ("Atsispaudimai nuo darbastalio • 3×6–8", "Palik 2–3 pakart. rezerve; jei riešai jautrūs – ant kumščių."),
            ("Trauka ant žiedų (~45°) • 3×8–10", "Delnai natūraliai sukasi į neutralią padėtį."),
            ("Alkūnė: riešo lenkimai (2,5 kg) • 3×12–15", "Dilbis ant šlaunies, nuleisk lėtai per 3–4 sek."),
            ("Alkūnė: dilbio sukimas (2,5 kg) • 2–3×10–12", "Hantelį laikyk per vidurį, lėtai suk delnu žemyn."),
        ],
        "An": [
            ("Dubens kėlimas su diržu (20 kg) • 3–4×10–12", "Spausk per kulnus ir visą laiką stumk kelius į išorę prieš diržą."),
            ("Pasėdėjimas prie sienos (~45°) • 3×30–45s", "Negiliai, blauzdos vertikalios. Neturi skaudėti po girnele."),
            ("Kojos atvedimas į šoną stovint • 3×12–15", "Prisilaikant sienos ~30–40° į šoną, 1 sek. pauzė viršuje."),
            ("Pasistiebimai blauzdoms • 3×15", "Abiem kojom lėtai, be svorio rankose."),
            ("Korpusas: lenta (Plank) • 3 serijos", "Nugara tiesi, įtemptas presas ir sėdmenys."),
        ],
        "Kt": [
            ("Pečių ir riešų apšilimas (3 min)", "Paruošk sąnarius prieš krūvį."),
            ("Atsispaudimai nuo darbastalio / lygiagretės su kojų pagalba • 3×6–8", "Nesugniaužk rankenų iš visų jėgų, leiskis lėtai."),
            ("Trauka ant žiedų (~45°) • 3×8–10", "Kontroliuotas judesys, be inercijos."),
            ("Alkūnė: riešo lenkimai (2,5 kg) • 3×12–15", "3–4 sek. lėtas nuleidimas."),
            ("Alkūnė: dilbio sukimas (2,5 kg) • 2–3×10–12", "Kontroliuotas sukimas be aštraus dūrio."),
        ],
        "Pn": [
            ("Dubens kėlimas su diržu (20–32 kg) • 4×10–12", "Pauzė 1–2 sek. viršuje, keliai stumiami į išorę."),
            ("Lenkimasis per klubus be svorio (Good Morning) • 3×12", "Keliai vos sulenkti, tiesi nugara – saugo dilbius."),
            ("Pasėdėjimas prie sienos (~45°) • 3×30–45s", "Naudok laikmatį viršuje."),
            ("Kojos atvedimas stovint + blauzdos • 3×15", "Stabilizatoriai pasiruošimui sezono vaikščiojimui."),
            ("Korpusas: lenta arba negyvas vabalas • 3 serijos", "Be kabėjimo ant skersinio."),
        ],
    },
    "Pilnas": {
        "Pr": [
            ("Apšilimas + riešo lenkimai (2,5–5 kg) • 2×12", "Lėtas 3 sek. nuleidimas sausgyslių paruošimui."),
            ("Lygiagretės • 3–4×6–8", "Leiskis lėtai iki ~90°, palik 2–3 pakart. rezerve."),
            ("Trauka ant žiedų (~45°) • 3×10", "Švarus judesys be trūkčiojimo."),
            ("Alkūnė: pronacija (2,5–3,5 kg) • 2×12", "Profilaktika vidinei sausgyslei."),
        ],
        "An": [
            ("Dubens kėlimas su diržu (32 kg gira) • 3–4×12–15", "Keliai į išorę, pauzė viršuje."),
            ("Pasėdėjimas prie sienos (~45°) • 3×45s", "Deginimas šlaunyse, bet ne kelio viduje."),
            ("Kojos atvedimas į šoną stovint • 3×15", "Kiekvienai kojai lėtai."),
            ("Pasistiebimai blauzdoms • 3×15", "Pilna amplitude."),
            ("Korpusas: kojų kėlimas ant lygiagrečių • 3 ser.", "Be siūbavimo."),
        ],
        "Kt": [
            ("Apšilimas + riešo lenkimai (2,5–5 kg) • 2×12", "Paruošk vidinę alkūnės pusę."),
            ("Lygiagretės • 3–4×6–8", "Be staigaus kritimo žemyn."),
            ("Prisitraukimai ant žiedų (neutraliai) • 3×2–5", "Tik švarūs, delnai laisvai sukasi."),
            ("Trauka ant žiedų (~45°) • 2×10", "Papildoma apimtis nugarai."),
        ],
        "Pn": [
            ("Dubens kėlimas su diržu (32 kg gira) • 3×12–15", "Spausk per kulnus."),
            ("Rumuniška mirties trauka (2×20 kg) • 3×8–10", "Abiem kojom, keliai vos sulenkti (~15°), stebėk dilbius."),
            ("Pasėdėjimas prie sienos (~45°) • 3×45s", "Blauzdos vertikalios."),
            ("Kojos atvedimas stovint + blauzdos • 3×15", "Kontroliuotas tempas."),
            ("Korpusas: lenta arba kojų kėlimas • 3 ser.", "Įtemptas presas."),
        ],
    },
}

# --- GREITI PATIEKALAI (GALIMA LENGVAI PASIKEISTI ČIA) ---
QUICK_MEALS = [
    {"label": "🍳 3 kiaušiniai + duona\n420 kcal | 24g b.", "name": "3 kiaušiniai + duona", "kcal": 420, "p": 24, "c": 26, "f": 24},
    {"label": "🥣 Varškė 200 g\n260 kcal | 34g b.", "name": "Varškė 200 g (9%)", "kcal": 260, "p": 34, "c": 6, "f": 10},
    {"label": "🥩 Mėsa + garnyras\n650 kcal | 45g b.", "name": "Kiauliena/jautiena su garnyru", "kcal": 650, "p": 45, "c": 50, "f": 28},
    {"label": "🍗 Vištiena + daržovės\n480 kcal | 48g b.", "name": "Vištiena su daržovėmis", "kcal": 480, "p": 48, "c": 25, "f": 18},
    {"label": "🐟 Žuvis + daržovės\n450 kcal | 40g b.", "name": "Kepta žuvis su daržovėmis", "kcal": 450, "p": 40, "c": 15, "f": 24},
    {"label": "☕ Kava su pienu\n60 kcal | 3g b.", "name": "Kava su pienu", "kcal": 60, "p": 3, "c": 5, "f": 3},
]

WORKOUT_COLS = ["Data", "Diena", "Rezimas", "Atlikta", "Pratimai", "Pastabos"]
CHECKIN_COLS = ["Data", "Alkunes", "Kairys_kelis", "Dubens_sonai", "Svoris_kg", "Pastaba"]
MEAL_COLS = ["Data", "Patiekalas", "Kcal", "Baltymai", "Angliavandeniai", "Riebalai"]

# --- SESSION STATE INICIJAVIMAS ---
defaults = {
    "page": "menu",
    "active_day": "Pr",
    "workout_mode": "Tausojantis",
    "done_map": {},
    "kcal_target": DEFAULT_KCAL,
    "prot_target": DEFAULT_PROTEIN,
    "meal_name": "",
    "meal_kcal": 0,
    "meal_prot": 0,
    "meal_carb": 0,
    "meal_fat": 0,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# --- DUOMENŲ SAUGOJIMAS (GOOGLE SHEETS ARBA VIETINIS CSV) ---
def has_gsheets_config() -> bool:
    try:
        return "gcp_service_account" in st.secrets and "spreadsheet_url" in st.secrets
    except Exception:
        return False


def get_gemini_key() -> str | None:
    try:
        return st.secrets.get("GEMINI_API_KEY") or st.secrets.get("gemini_api_key")
    except Exception:
        return None


@st.cache_resource(ttl=300)
def get_spreadsheet():
    import gspread
    from google.oauth2.service_account import Credentials

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]), scopes=scopes
    )
    client = gspread.authorize(creds)
    return client.open_by_url(st.secrets["spreadsheet_url"])


def get_or_create_worksheet(sheet_name: str, columns: list[str]):
    import gspread

    sh = get_spreadsheet()
    try:
        ws = sh.worksheet(sheet_name)
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet(title=sheet_name, rows=1000, cols=len(columns))
        ws.append_row(columns)
    return ws


@st.cache_data(ttl=45)
def load_df(sheet_name: str, csv_file: str, columns: list[str]) -> pd.DataFrame:
    if has_gsheets_config():
        try:
            ws = get_or_create_worksheet(sheet_name, columns)
            records = ws.get_all_records()
            if not records:
                return pd.DataFrame(columns=columns)
            df = pd.DataFrame(records)
            for col in columns:
                if col not in df.columns:
                    df[col] = ""
            return df[columns]
        except Exception as e:
            st.warning(f"Google Sheets klaida ({e}). Laikinai naudojamas vietinis CSV.")
    if os.path.exists(csv_file):
        df = pd.read_csv(csv_file)
        for col in columns:
            if col not in df.columns:
                df[col] = ""
        return df[columns]
    return pd.DataFrame(columns=columns)


def append_row(sheet_name: str, csv_file: str, row_dict: dict, columns: list[str]):
    if has_gsheets_config():
        ws = get_or_create_worksheet(sheet_name, columns)
        ws.append_row([row_dict.get(c, "") for c in columns])
    else:
        df = load_df(sheet_name, csv_file, columns)
        df = pd.concat([df, pd.DataFrame([row_dict])], ignore_index=True)
        df.to_csv(csv_file, index=False)
    st.cache_data.clear()


def delete_row_by_index(sheet_name: str, csv_file: str, row_idx: int, columns: list[str]):
    if has_gsheets_config():
        ws = get_or_create_worksheet(sheet_name, columns)
        ws.delete_rows(int(row_idx) + 2)  # 1-a eilutė yra antraštė
    else:
        df = load_df(sheet_name, csv_file, columns)
        if 0 <= row_idx < len(df):
            df = df.drop(index=row_idx).reset_index(drop=True)
            df.to_csv(csv_file, index=False)
    st.cache_data.clear()


# --- GEMINI MAISTO SKAIČIUOKLĖ ---
def estimate_meal_with_gemini(text: str) -> dict:
    api_key = get_gemini_key()
    if not api_key:
        raise RuntimeError("Nerastas GEMINI_API_KEY raktas Streamlit Secrets nustatymuose.")

    from google import genai

    client = genai.Client(api_key=api_key)
    prompt = (
        "Tu esi mitybos skaičiuoklė. Apskaičiuok apytiksles kalorijas ir makroelementus "
        "pagal lietuvišką patiekalo aprašymą. Grąžink TIK gryną JSON objektą be jokio kito teksto:\n"
        '{"patiekalas": "trumpas pavadinimas", "kcal": 0, "baltymai": 0, "angliavandeniai": 0, "riebalai": 0}\n'
        "Visi skaičiai turi būti sveikieji skaičiai (int).\n"
        f"Patiekalas: {text}"
    )

    last_err = None
    for model_name in ["gemini-3.5-flash-lite", "gemini-2.5-flash"]:
        try:
            resp = client.models.generate_content(model=model_name, contents=prompt)
            raw = (resp.text or "").strip()
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            if not match:
                raise ValueError("Nepavyko atpažinti JSON atsakymo.")
            data = json.loads(match.group(0))
            return {
                "patiekalas": str(data.get("patiekalas", text[:45])),
                "kcal": max(0, int(round(float(data.get("kcal", 0))))),
                "baltymai": max(0, int(round(float(data.get("baltymai", 0))))),
                "angliavandeniai": max(0, int(round(float(data.get("angliavandeniai", 0))))),
                "riebalai": max(0, int(round(float(data.get("riebalai", 0))))),
            }
        except Exception as e:
            last_err = e
    raise RuntimeError(f"Gemini klaida: {last_err}")


# --- LAIKMATIS (POILSIS IR SIENA) ---
def render_timer():
    components.html(
        """
        <div style="background:#1E293B; border:1px solid #334155; border-radius:12px; padding:10px 12px; font-family:sans-serif;">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
            <span style="font-size:14px; color:#94A3B8; font-weight:700;">⏱️ Laikmatis (siena / poilsis)</span>
            <span id="t" style="font-size:26px; font-weight:800; font-family:monospace; color:#F59E0B;">00:00</span>
          </div>
          <div style="display:grid; grid-template-columns:repeat(5, 1fr); gap:6px;">
            <button onclick="st(30)" style="padding:11px 2px; border-radius:8px; border:none; background:#334155; color:#fff; font-weight:700; font-size:14px;">30s</button>
            <button onclick="st(45)" style="padding:11px 2px; border-radius:8px; border:none; background:#334155; color:#fff; font-weight:700; font-size:14px;">45s</button>
            <button onclick="st(60)" style="padding:11px 2px; border-radius:8px; border:none; background:#334155; color:#fff; font-weight:700; font-size:14px;">60s</button>
            <button onclick="st(90)" style="padding:11px 2px; border-radius:8px; border:none; background:#334155; color:#fff; font-weight:700; font-size:14px;">90s</button>
            <button onclick="sp()" style="padding:11px 2px; border-radius:8px; border:none; background:#DC2626; color:#fff; font-weight:700; font-size:14px;">Stop</button>
          </div>
        </div>
        <script>
          let iv = null;
          function beep() {
            try {
              const ctx = new (window.AudioContext || window.webkitAudioContext)();
              [0, 0.22].forEach(o => {
                const osc = ctx.createOscillator();
                const g = ctx.createGain();
                osc.frequency.value = 880;
                g.gain.value = 0.25;
                osc.connect(g); g.connect(ctx.destination);
                osc.start(ctx.currentTime + o);
                osc.stop(ctx.currentTime + o + 0.15);
              });
            } catch(e) {}
          }
          function sp() {
            if (iv) clearInterval(iv);
            const el = document.getElementById("t");
            el.textContent = "00:00"; el.style.color = "#F59E0B";
          }
          function st(sec) {
            if (iv) clearInterval(iv);
            let left = sec;
            const draw = () => {
              const m = String(Math.floor(left / 60)).padStart(2, "0");
              const s = String(left % 60).padStart(2, "0");
              const el = document.getElementById("t");
              el.textContent = m + ":" + s;
              el.style.color = left <= 5 ? "#22C55E" : "#F59E0B";
            };
            draw();
            iv = setInterval(() => {
              left -= 1;
              if (left <= 0) {
                clearInterval(iv);
                const el = document.getElementById("t");
                el.textContent = "BAIGTA!"; el.style.color = "#22C55E";
                beep();
              } else { draw(); }
            }, 1000);
          }
        </script>
        """,
        height=112,
    )


def go(page: str, day: str | None = None):
    st.session_state.page = page
    if day is not None:
        st.session_state.active_day = day
    st.rerun()


def close_button(suffix: str):
    if st.button("✖ UŽDARYTI / GRĮŽTI Į MENIU", key=f"btn_close_{suffix}", width="stretch"):
        go("menu")


# --- UŽKRAUNAM DUOMENIS ---
df_w = load_df("Treniruotes", "treniruotes.csv", WORKOUT_COLS)
df_c = load_df("Savijauta", "savijauta.csv", CHECKIN_COLS)
df_m = load_df("Mityba", "mityba.csv", MEAL_COLS)

today_str = str(date.today())
today_meals = df_m[df_m["Data"].astype(str) == today_str] if not df_m.empty else pd.DataFrame(columns=MEAL_COLS)
today_kcal = int(pd.to_numeric(today_meals["Kcal"], errors="coerce").fillna(0).sum()) if not today_meals.empty else 0
today_prot = int(pd.to_numeric(today_meals["Baltymai"], errors="coerce").fillna(0).sum()) if not today_meals.empty else 0


# =====================================================================
# 1. PAGRINDINIS MENIU
# =====================================================================
if st.session_state.page == "menu":
    st.markdown("<h2 style='text-align:center; margin-bottom:0.4rem;'>💪 DIRBTUVIŲ SPORTAS</h2>", unsafe_allow_html=True)

    # Ryto saugiklio juosta
    if not df_c.empty:
        last_c = df_c.iloc[-1]
        max_s = int(
            max(
                pd.to_numeric(last_c.get("Alkunes", 0), errors="coerce") or 0,
                pd.to_numeric(last_c.get("Kairys_kelis", 0), errors="coerce") or 0,
                pd.to_numeric(last_c.get("Dubens_sonai", 0), errors="coerce") or 0,
            )
        )
        d_txt = str(last_c.get("Data", ""))
        if max_s >= 5:
            st.error(f"🔴 Saugiklis ({d_txt}, {max_s}/10): sąnariai jautrūs – mažink krūvį arba ilsėkis.")
        elif max_s >= 3:
            st.warning(f"🟡 Signalas ({d_txt}, {max_s}/10): krūvio nedidink, laikykis tausojančio plano.")
        else:
            st.success(f"🟢 Sąnariai ramūs ({d_txt}, {max_s}/10): dirbk su 2–3 pakart. rezervu.")

    # Didelis MITYBOS mygtukas su gyvais skaičiais
    kcal_t = st.session_state.kcal_target
    prot_t = st.session_state.prot_target
    if st.button(
        f"🍽️ MITYBA ŠIANDIEN\n{today_kcal} / {kcal_t} kcal  •  {today_prot} / {prot_t} g baltymų",
        key="menu_food",
        width="stretch",
    ):
        go("nutrition")

    st.markdown("#### 🏋️ 4 dienų planas (Pr–An, Kt–Pn)")
    mode = st.segmented_control(
        "Režimas",
        options=["Tausojantis", "Pilnas"],
        default=st.session_state.workout_mode,
        label_visibility="collapsed",
        width="stretch",
    )
    if mode:
        st.session_state.workout_mode = mode

    today_wd = date.today().weekday()
    if today_wd in (2, 5, 6):
        st.caption("Šiandien poilsio diena (šeštadienį gali padaryti 5 min. alkūnei su 2,5 kg).")

    for code, title, wd in DAYS_INFO:
        is_today = wd == today_wd
        tag = "  ⭐ ŠIANDIEN" if is_today else ""
        key_name = f"menu_today_{code}" if is_today else f"menu_day_{code}"
        if st.button(f"{title}{tag}", key=key_name, width="stretch"):
            go("workout", day=code)

    st.markdown("#### 📋 Stebėjimas")
    if st.button("🌅 RYTO SAVIJAUTA IR SVORIS", key="menu_morning", width="stretch"):
        go("morning")
    if st.button("📊 ISTORIJA IR GRAFIKAI", key="menu_history", width="stretch"):
        go("history")

    storage_txt = "☁️ Google Sheets" if has_gsheets_config() else "💾 Vietinis CSV"
    ai_txt = "🤖 Gemini aktyvus" if get_gemini_key() else "✍️ Mityba be AI rakto"
    st.caption(f"{storage_txt}  •  {ai_txt}")


# =====================================================================
# 2. TRENIRUOTĖS EKRANAS (4–5 DIDELI MYGTUKAI)
# =====================================================================
elif st.session_state.page == "workout":
    close_button("w")

    day_code = st.session_state.active_day
    mode = st.session_state.workout_mode
    day_title = dict((c, t) for c, t, _ in DAYS_INFO).get(day_code, day_code)
    exercises = PLANS[mode][day_code]

    st.markdown(f"### {day_title}")
    st.caption(f"Režimas: **{mode}** • Palik 2–3 pakartojimus rezerve.")

    render_timer()

    done_count = 0
    done_names = []
    for idx, (ex_title, ex_tip) in enumerate(exercises):
        map_key = f"{day_code}_{mode}_{idx}"
        is_done = st.session_state.done_map.get(map_key, False)
        if is_done:
            done_count += 1
            done_names.append(ex_title)

        btn_prefix = "ex_done_" if is_done else "ex_todo_"
        icon = "✅ " if is_done else "⬜ "
        if st.button(f"{icon}{ex_title}", key=f"{btn_prefix}{idx}", width="stretch"):
            st.session_state.done_map[map_key] = not is_done
            st.rerun()
        st.caption(f"↳ {ex_tip}")

    st.progress(done_count / len(exercises), text=f"Atlikta: {done_count} / {len(exercises)}")

    w_date = st.date_input("Data", value=date.today(), key="w_date_inp")
    w_notes = st.text_input("Pastaba (nebūtina)", placeholder="Pvz., alkūnė rami, svoris 20 kg")

    if st.button("💾 IŠSAUGOTI TRENIRUOTĘ", key="btn_save_w", width="stretch"):
        if done_count == 0:
            st.warning("Bakstelėk bent vieną atliktą pratimą.")
        else:
            append_row(
                "Treniruotes",
                "treniruotes.csv",
                {
                    "Data": str(w_date),
                    "Diena": day_title,
                    "Rezimas": mode,
                    "Atlikta": f"{done_count}/{len(exercises)}",
                    "Pratimai": " | ".join(done_names),
                    "Pastabos": w_notes,
                },
                WORKOUT_COLS,
            )
            # Išvalom žymėjimus šiai dienai
            for idx in range(len(exercises)):
                st.session_state.done_map.pop(f"{day_code}_{mode}_{idx}", None)
            st.toast("Treniruotė išsaugota!", icon="✅")
            go("menu")


# =====================================================================
# 3. HIBRIDINĖ MITYBA (GREITI MYGTUKAI + GEMINI AI + RANKINIS)
# =====================================================================
elif st.session_state.page == "nutrition":
    close_button("n")

    # Saugus formos išvalymas prieš atvaizduojant laukelius
    if st.session_state.pop("clear_meal_form", False):
        st.session_state.meal_name = ""
        st.session_state.meal_kcal = 0
        st.session_state.meal_prot = 0
        st.session_state.meal_carb = 0
        st.session_state.meal_fat = 0

    st.markdown("### 🍽️ Mityba ir kalorijos")
    m_date = st.date_input("Data", value=date.today(), key="m_date_inp")
    sel_date_str = str(m_date)

    day_meals = df_m[df_m["Data"].astype(str) == sel_date_str] if not df_m.empty else pd.DataFrame(columns=MEAL_COLS)
    cur_kcal = int(pd.to_numeric(day_meals["Kcal"], errors="coerce").fillna(0).sum()) if not day_meals.empty else 0
    cur_prot = int(pd.to_numeric(day_meals["Baltymai"], errors="coerce").fillna(0).sum()) if not day_meals.empty else 0

    kcal_t = st.session_state.kcal_target
    prot_t = st.session_state.prot_target
    liko_kcal = kcal_t - cur_kcal
    liko_prot = max(0, prot_t - cur_prot)

    st.progress(
        min(1.0, cur_kcal / kcal_t) if kcal_t > 0 else 0.0,
        text=f"🔥 Kalorijos: {cur_kcal} / {kcal_t} kcal (liko {liko_kcal} kcal)",
    )
    st.progress(
        min(1.0, cur_prot / prot_t) if prot_t > 0 else 0.0,
        text=f"🥩 Baltymai: {cur_prot} / {prot_t} g (liko {liko_prot} g)",
    )

    with st.expander("⚙️ Koreguoti dienos tikslus"):
        c_t1, c_t2 = st.columns(2)
        st.session_state.kcal_target = c_t1.number_input("Tikslas kcal", 1500, 4000, kcal_t, step=50)
        st.session_state.prot_target = c_t2.number_input("Baltymai (g)", 80, 260, prot_t, step=5)

    # --- 1) GREITI PATIEKALAI (1 PASPAUDIMAS) ---
    st.markdown("#### ⚡ Greitas pridėjimas (1 paspaudimas)")
    col_a, col_b = st.columns(2)
    for idx, qm in enumerate(QUICK_MEALS):
        target_col = col_a if idx % 2 == 0 else col_b
        if target_col.button(qm["label"], key=f"quick_meal_{idx}", width="stretch"):
            append_row(
                "Mityba",
                "mityba.csv",
                {
                    "Data": sel_date_str,
                    "Patiekalas": qm["name"],
                    "Kcal": qm["kcal"],
                    "Baltymai": qm["p"],
                    "Angliavandeniai": qm["c"],
                    "Riebalai": qm["f"],
                },
                MEAL_COLS,
            )
            st.toast(f"Pridėta: {qm['name']}", icon="🍽️")
            st.rerun()

    st.divider()

    # --- 2) GEMINI AI SKAIČIUOKLĖ (TEKSTU ARBA BALSU PER KLAVIATŪRĄ) ---
    st.markdown("#### 🤖 Apskaičiuoti naują patiekalą (AI arba ranka)")
    ai_input = st.text_input(
        "Parašyk arba padiktuok per telefono mikrofoną:",
        placeholder="Pvz.: 200 g kiaulienos sprandinės, 3 bulvės, agurkai",
        key="ai_meal_query",
    )

    if get_gemini_key():
        if st.button("🤖 APSKAIČIUOTI SU GEMINI", key="btn_ai_calc", width="stretch"):
            if not ai_input.strip():
                st.warning("Įrašyk arba padiktuok, ką suvalgei.")
            else:
                with st.spinner("Skaičiuojama..."):
                    try:
                        res = estimate_meal_with_gemini(ai_input.strip())
                        st.session_state.meal_name = res["patiekalas"]
                        st.session_state.meal_kcal = res["kcal"]
                        st.session_state.meal_prot = res["baltymai"]
                        st.session_state.meal_carb = res["angliavandeniai"]
                        st.session_state.meal_fat = res["riebalai"]
                        st.toast("Apskaičiuota! Patikrink ir spausk Išsaugoti.", icon="🤖")
                        st.rerun()
                    except Exception as e:
                        st.error(str(e))
    else:
        st.caption("💡 Pridėk `GEMINI_API_KEY` į Streamlit Secrets, kad veiktų automatinis AI skaičiavimas. Kol kas gali suvesti skaičius ranka žemiau.")

    # --- 3) PATVIRTINIMAS / RANKINIS ĮVEDIMAS ---
    st.text_input("Patiekalas", key="meal_name", placeholder="Patiekalo pavadinimas")
    mc1, mc2 = st.columns(2)
    mc1.number_input("Kalorijos (kcal)", min_value=0, max_value=5000, step=10, key="meal_kcal")
    mc2.number_input("Baltymai (g)", min_value=0, max_value=300, step=1, key="meal_prot")
    mc3, mc4 = st.columns(2)
    mc3.number_input("Angliavandeniai (g)", min_value=0, max_value=500, step=1, key="meal_carb")
    mc4.number_input("Riebalai (g)", min_value=0, max_value=300, step=1, key="meal_fat")

    if st.button("💾 PRIDĖTI VALGĮ", key="btn_save_meal", width="stretch"):
        if not st.session_state.meal_name.strip() or st.session_state.meal_kcal <= 0:
            st.warning("Įvesk pavadinimą ir kalorijas (daugiau nei 0).")
        else:
            append_row(
                "Mityba",
                "mityba.csv",
                {
                    "Data": sel_date_str,
                    "Patiekalas": st.session_state.meal_name.strip(),
                    "Kcal": int(st.session_state.meal_kcal),
                    "Baltymai": int(st.session_state.meal_prot),
                    "Angliavandeniai": int(st.session_state.meal_carb),
                    "Riebalai": int(st.session_state.meal_fat),
                },
                MEAL_COLS,
            )
            st.session_state.clear_meal_form = True
            st.toast("Valgis išsaugotas!", icon="✅")
            st.rerun()

    # --- 4) PASIRINKTOS DIENOS VALGIAI SU TRYNIMU ---
    st.divider()
    st.markdown(f"#### 📋 Valgiai ({sel_date_str})")
    if not day_meals.empty:
        for orig_idx, row in day_meals.iloc[::-1].iterrows():
            r1, r2 = st.columns([5, 1])
            r1.markdown(
                f"**{row['Patiekalas']}**  \n"
                f"`{row['Kcal']} kcal` • `{row['Baltymai']}g B` • `{row['Angliavandeniai']}g A` • `{row['Riebalai']}g R`"
            )
            if r2.button("✖", key=f"del_meal_{orig_idx}", width="stretch"):
                delete_row_by_index("Mityba", "mityba.csv", int(orig_idx), MEAL_COLS)
                st.toast("Ištrinta", icon="🗑️")
                st.rerun()
    else:
        st.caption("Šią dieną dar nėra įrašytų valgių.")


# =====================================================================
# 4. RYTO SAVIJAUTA IR SVORIS
# =====================================================================
elif st.session_state.page == "morning":
    close_button("m")

    st.markdown("### 🌅 Ryto savijauta ir svoris")
    st.caption("Įvertink sustingimą ar maudimą **atsikėlus ryte** (0 = idealu, 10 = stiprus skausmas).")

    c_date = st.date_input("Data", value=date.today(), key="c_date_inp")
    alk = st.slider("Alkūnių vidinė pusė", 0, 10, 0)
    kel = st.slider("Kairys kelis", 0, 10, 0)
    dub = st.slider("Dubens šonai (klubai)", 0, 10, 0)

    svoris = st.number_input(
        "Svoris ryte, kg (palik 0, jei nesisvėrei)",
        min_value=0.0,
        max_value=150.0,
        value=0.0,
        step=0.1,
        format="%.1f",
    )

    maks = max(alk, kel, dub)
    if maks <= 2:
        st.success("🟢 Žalia šviesa: sąnariai atsistatė gerai.")
    elif maks <= 4:
        st.warning("🟡 Geltonas signalas: krūvio nedidink.")
    else:
        st.error("🔴 Raudonas saugiklis: kitą treniruotę mažink krūvį perpus arba ilsėkis.")

    c_note = st.text_input("Pastaba (nebūtina)", placeholder="Pvz., miegojau su pagalve tarp kelių")

    if st.button("💾 IŠSAUGOTI RYTO ĮVERTINIMĄ", key="btn_save_c", width="stretch"):
        append_row(
            "Savijauta",
            "savijauta.csv",
            {
                "Data": str(c_date),
                "Alkunes": alk,
                "Kairys_kelis": kel,
                "Dubens_sonai": dub,
                "Svoris_kg": svoris if svoris > 0 else "",
                "Pastaba": c_note,
            },
            CHECKIN_COLS,
        )
        st.toast("Ryto savijauta išsaugota!", icon="✅")
        go("menu")


# =====================================================================
# 5. ISTORIJA IR GRAFIKAI
# =====================================================================
elif st.session_state.page == "history":
    close_button("h")
    st.markdown("### 📊 Istorija ir grafikai")

    m1, m2 = st.columns(2)
    m1.metric("Viso treniruočių", len(df_w))
    if not df_m.empty:
        daily_kcal = (
            df_m.assign(Kcal=pd.to_numeric(df_m["Kcal"], errors="coerce").fillna(0))
            .groupby("Data")["Kcal"]
            .sum()
        )
        avg_7 = int(daily_kcal.tail(7).mean())
        m2.metric("Vid. kcal (pask. 7 d.)", f"{avg_7} kcal")
    else:
        m2.metric("Vid. kcal (pask. 7 d.)", "—")

    # Svorio grafikas + 7 dienų vidurkis
    if not df_c.empty:
        chart_c = df_c.copy()
        w_vals = pd.to_numeric(chart_c["Svoris_kg"], errors="coerce")
        valid_w = chart_c.loc[w_vals.notna() & (w_vals > 0), ["Data"]].copy()
        if not valid_w.empty:
            st.subheader("⚖️ Svoris (kg) ir 7 d. vidurkis")
            valid_w["Svoris"] = w_vals.loc[valid_w.index]
            valid_w["7d_vidurkis"] = valid_w["Svoris"].rolling(7, min_periods=1).mean()
            st.line_chart(valid_w.set_index("Data")[["Svoris", "7d_vidurkis"]])

        st.subheader("🦴 Sąnarių savijauta rytais")
        for col in ["Alkunes", "Kairys_kelis", "Dubens_sonai"]:
            chart_c[col] = pd.to_numeric(chart_c[col], errors="coerce")
        st.line_chart(chart_c.set_index("Data")[["Alkunes", "Kairys_kelis", "Dubens_sonai"]])

    # Dienos kalorijų grafikas
    if not df_m.empty:
        st.subheader("🔥 Dienos kalorijos")
        daily_cal_df = (
            df_m.assign(Kcal=pd.to_numeric(df_m["Kcal"], errors="coerce").fillna(0))
            .groupby("Data", as_index=True)["Kcal"]
            .sum()
        )
        st.bar_chart(daily_cal_df.tail(14))

    # Paskutinės treniruotės
    st.subheader("🏋️ Paskutinės treniruotės")
    if not df_w.empty:
        for _, row in df_w.iloc[::-1].head(10).iterrows():
            with st.expander(f"📅 {row['Data']} • {row['Diena']} ({row['Atlikta']})"):
                st.caption(f"Režimas: {row['Rezimas']}")
                for p in str(row.get("Pratimai", "")).split(" | "):
                    if p:
                        st.write(f"• {p}")
                if str(row.get("Pastabos", "")).strip():
                    st.caption(f"Pastaba: {row['Pastabos']}")
    else:
        st.info("Dar nėra išsaugotų treniruočių.") os
from datetime import date
import pandas as pd
import streamlit as st

# --- PUSLAPIO NUSTATYMAI (PRITAIKYTA TELEFONUI) ---
st.set_page_config(
    page_title="Dirbtuvių Sportas",
    page_icon="💪",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Minimalus mobilus tarpų sumažinimas viršuje ir didesni mygtukai nykščiui
st.html(
    """
    <style>
      .block-container {
        padding-top: 1.1rem !important;
        padding-bottom: 3rem !important;
        padding-left: 0.9rem !important;
        padding-right: 0.9rem !important;
      }
      div.stButton > button {
        min-height: 3rem;
        font-weight: 600;
        font-size: 1rem;
      }
    </style>
    """
)

# --- TRENIRUOČIŲ PLANAI ---
PLANS = {
    "1–2 sav.": [
        {
            "id": "apsilimas",
            "name": "Apšilimas + lėti riešo lenkimai",
            "target": "2 × 12 (2,5–5 kg)",
            "sets": 2,
            "default": "5 kg | 12-12",
            "tip": "Pečių/riešų prasukimas; hantelį nuleisk lėtai per 3 sek.",
        },
        {
            "id": "lygiagretes",
            "name": "Lygiagretės",
            "target": "3 × 5–6",
            "sets": 3,
            "default": "5-5-5",
            "tip": "Pečiai nuleisti, leistis lėtai, be kritimo žemyn.",
        },
        {
            "id": "ziedai_trauka",
            "name": "Trauka ant žiedų (~45°)",
            "target": "3 × 8–10",
            "sets": 3,
            "default": "8-8-8",
            "tip": "Riešai natūraliai sukasi į neutralią padėtį.",
        },
        {
            "id": "dubens_kelimas",
            "name": "Dubens kėlimas su diržu virš kelių",
            "target": "3 × 10–12 (20 kg)",
            "sets": 3,
            "default": "20 kg | 10-10-10",
            "tip": "Spausk per kulnus ir visą laiką stumk kelius į išorę prieš diržą.",
        },
        {
            "id": "rdl",
            "name": "Rumuniška mirties trauka (RDL)",
            "target": "3 × 8–10 (2×20 kg)",
            "sets": 3,
            "default": "2×20 kg | 8-8-8",
            "tip": "Abiem kojom, keliai vos sulenkti (~15°), stebėk dilbius.",
        },
        {
            "id": "siena",
            "name": "Pasėdėjimas prie sienos (~45°)",
            "target": "3 × 30 sek.",
            "sets": 3,
            "default": "30s-30s-30s",
            "tip": "Negiliai, blauzdos vertikalios. Neturi skaudėti po girnele.",
        },
        {
            "id": "atvedimas",
            "name": "Kojos atvedimas į šoną stovint",
            "target": "2 × 12–15 / kojai",
            "sets": 2,
            "default": "12-12",
            "tip": "Prisilaikant sienos, lėtai ~30–40° į šoną, 1 sek. pauzė viršuje.",
        },
        {
            "id": "blauzdos",
            "name": "Pasistiebimai blauzdoms",
            "target": "2 × 15",
            "sets": 2,
            "default": "15-15",
            "tip": "Abiem kojom lėtai, pilna amplitude.",
        },
        {
            "id": "korpusas",
            "name": "Kojų kėlimas ant lygiagrečių / lenta",
            "target": "2–3 serijos",
            "sets": 3,
            "default": "3 ser.",
            "tip": "Be kabėjimo ant skersinio, kol stiprėja suėmimas.",
        },
    ],
    "3–4 sav.": [
        {
            "id": "apsilimas",
            "name": "Apšilimas + lėti riešo lenkimai",
            "target": "2 × 12 (2,5–5 kg)",
            "sets": 2,
            "default": "5 kg | 12-12",
            "tip": "Lėtas 3 sek. nuleidimas paruošia vidinę alkūnės sausgyslę.",
        },
        {
            "id": "lygiagretes",
            "name": "Lygiagretės",
            "target": "4 × 6–8",
            "sets": 4,
            "default": "6-6-6-6",
            "tip": "Palik 2–3 pakartojimus rezerve.",
        },
        {
            "id": "prisitraukimai",
            "name": "Prisitraukimai ant žiedų (neutraliai)",
            "target": "3 × 2–3",
            "sets": 3,
            "default": "2-2-2",
            "tip": "Tik švarūs, be inercijos; delnai laisvai sukasi.",
        },
        {
            "id": "ziedai_trauka",
            "name": "Trauka ant žiedų (~45°)",
            "target": "2 × 8–10",
            "sets": 2,
            "default": "10-10",
            "tip": "Kontroliuotas nuleidimas.",
        },
        {
            "id": "dubens_kelimas",
            "name": "Dubens kėlimas su diržu virš kelių",
            "target": "3 × 12–15 (20–32 kg)",
            "sets": 3,
            "default": "32 kg | 12-12-12",
            "tip": "Spausk kelius į išorę prieš diržą, viršuje 1–2 sek. įtempk sėdmenis.",
        },
        {
            "id": "rdl",
            "name": "Rumuniška mirties trauka (RDL)",
            "target": "3 × 10–12 (2×20 kg)",
            "sets": 3,
            "default": "2×20 kg | 10-10-10",
            "tip": "Nugara tiesi, dubuo stumiamas atgal, dilbiai nepersitempia.",
        },
        {
            "id": "siena",
            "name": "Pasėdėjimas prie sienos (~45°)",
            "target": "3 × 40–45 sek.",
            "sets": 3,
            "default": "45s-45s-45s",
            "tip": "Naudok laikmatį viršuje. Jei kelis maudžia – kampą sumažink.",
        },
        {
            "id": "atvedimas",
            "name": "Kojos atvedimas į šoną stovint",
            "target": "3 × 12–15 / kojai",
            "sets": 3,
            "default": "15-15-15",
            "tip": "Stovint prie sienos, neatsilošiant liemeniu.",
        },
        {
            "id": "blauzdos",
            "name": "Pasistiebimai blauzdoms",
            "target": "3 × 15",
            "sets": 3,
            "default": "15-15-15",
            "tip": "Lėtas nusileidimas.",
        },
        {
            "id": "korpusas",
            "name": "Kojų kėlimas ant lygiagrečių / lenta",
            "target": "3 serijos",
            "sets": 3,
            "default": "3 ser.",
            "tip": "Kontroliuotas judesys be siūbavimo.",
        },
    ],
    "5+ sav.": [
        {
            "id": "apsilimas",
            "name": "Apšilimas + lėti riešo lenkimai",
            "target": "2 × 12 (5 kg)",
            "sets": 2,
            "default": "5 kg | 12-12",
            "tip": "Nepamiršk sausgyslių apšilimo net kai nieko nebeskauda.",
        },
        {
            "id": "lygiagretes",
            "name": "Lygiagretės",
            "target": "4 × 8–10",
            "sets": 4,
            "default": "8-8-8-8",
            "tip": "Lėta kontroliuojama fazė žemyn.",
        },
        {
            "id": "prisitraukimai",
            "name": "Prisitraukimai (žiedai / skersinis)",
            "target": "4 × 4–6",
            "sets": 4,
            "default": "4-4-4-4",
            "tip": "Didink po +1 pakart. kas savaitę tik jei rytais alkūnės ramios.",
        },
        {
            "id": "dubens_kelimas",
            "name": "Dubens kėlimas su diržu virš kelių",
            "target": "3 × 15 (32 kg gira)",
            "sets": 3,
            "default": "32 kg | 15-15-15",
            "tip": "Pauzė viršuje.",
        },
        {
            "id": "rdl",
            "name": "Rumuniška mirties trauka (RDL)",
            "target": "3 × 12 (2×20 kg)",
            "sets": 3,
            "default": "2×20 kg | 12-12-12",
            "tip": "Tiesi nugara, stabilūs keliai.",
        },
        {
            "id": "siena",
            "name": "Pasėdėjimas prie sienos (~45°)",
            "target": "3 × 45–60 sek.",
            "sets": 3,
            "default": "45s-45s-45s",
            "tip": "Deginimas šlaunyse, bet ne kelio viduje.",
        },
        {
            "id": "atvedimas",
            "name": "Kojos atvedimas į šoną + blauzdos",
            "target": "3 × 15",
            "sets": 3,
            "default": "15-15-15",
            "tip": "Stabilizatoriai pasiruošimui sezono vaikščiojimui.",
        },
        {
            "id": "korpusas",
            "name": "Kojų kėlimas / lenta",
            "target": "3 serijos",
            "sets": 3,
            "default": "3 ser.",
            "tip": "Įtemptas presas.",
        },
    ],
}

WORKOUT_COLS = ["Data", "Etapas", "Serijos", "Detales", "Pastabos"]
CHECKIN_COLS = ["Data", "Alkunes", "Kairys_kelis", "Dubens_sonai", "Svoris_kg", "Pastaba"]

# --- DUOMENŲ SAUGOJIMAS (GOOGLE SHEETS ARBA VIETINIS CSV) ---
def has_gsheets_config() -> bool:
    try:
        return "gcp_service_account" in st.secrets and "spreadsheet_url" in st.secrets
    except Exception:
        return False


@st.cache_resource(ttl=300)
def get_spreadsheet():
    import gspread
    from google.oauth2.service_account import Credentials

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]), scopes=scopes
    )
    client = gspread.authorize(creds)
    return client.open_by_url(st.secrets["spreadsheet_url"])


def get_or_create_worksheet(sheet_name: str, columns: list[str]):
    import gspread

    sh = get_spreadsheet()
    try:
        ws = sh.worksheet(sheet_name)
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet(title=sheet_name, rows=500, cols=len(columns))
        ws.append_row(columns)
    return ws


@st.cache_data(ttl=60)
def load_df(sheet_name: str, csv_file: str, columns: list[str]) -> pd.DataFrame:
    if has_gsheets_config():
        try:
            ws = get_or_create_worksheet(sheet_name, columns)
            records = ws.get_all_records()
            if not records:
                return pd.DataFrame(columns=columns)
            df = pd.DataFrame(records)
            for col in columns:
                if col not in df.columns:
                    df[col] = ""
            return df[columns]
        except Exception as e:
            st.warning(f"Nepavyko pasiekti Google Sheets ({e}). Naudojamas vietinis CSV.")
    if os.path.exists(csv_file):
        return pd.read_csv(csv_file)
    return pd.DataFrame(columns=columns)


def append_row(sheet_name: str, csv_file: str, row_dict: dict, columns: list[str]):
    if has_gsheets_config():
        ws = get_or_create_worksheet(sheet_name, columns)
        ws.append_row([row_dict.get(c, "") for c in columns])
    else:
        df = load_df(sheet_name, csv_file, columns)
        df = pd.concat([df, pd.DataFrame([row_dict])], ignore_index=True)
        df.to_csv(csv_file, index=False)
    st.cache_data.clear()


def find_last_exercise_log(df_w: pd.DataFrame, ex_name: str) -> str | None:
    if df_w.empty or "Detales" not in df_w.columns:
        return None
    prefix = f"{ex_name}:"
    for _, row in df_w.iloc[::-1].iterrows():
        details = str(row.get("Detales", ""))
        for part in details.split(" | "):
            if part.startswith(prefix):
                return f"{row.get('Data', '')} → {part.replace(prefix, '').strip()}"
    return None


# --- NARŠYKLĖS LAIKMATIS (POILSIS IR SIENA) ---
def render_mobile_timer():
    st.html(
        """
        <div style="background:#1E293B; border:1px solid #334155; border-radius:12px; padding:12px; margin-bottom:10px;">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
            <span style="font-size:0.9rem; color:#94A3B8; font-weight:600;">⏱️ Laikmatis (siena / poilsis)</span>
            <span id="wt-display" style="font-size:1.7rem; font-weight:800; font-family:monospace; color:#F59E0B;">00:00</span>
          </div>
          <div style="display:grid; grid-template-columns:repeat(5, 1fr); gap:6px;">
            <button onclick="window.wtStart(30)" style="padding:10px 4px; border-radius:8px; border:none; background:#334155; color:#F8FAFC; font-weight:700; font-size:0.85rem;">30s</button>
            <button onclick="window.wtStart(45)" style="padding:10px 4px; border-radius:8px; border:none; background:#334155; color:#F8FAFC; font-weight:700; font-size:0.85rem;">45s</button>
            <button onclick="window.wtStart(60)" style="padding:10px 4px; border-radius:8px; border:none; background:#334155; color:#F8FAFC; font-weight:700; font-size:0.85rem;">60s</button>
            <button onclick="window.wtStart(90)" style="padding:10px 4px; border-radius:8px; border:none; background:#334155; color:#F8FAFC; font-weight:700; font-size:0.85rem;">90s</button>
            <button onclick="window.wtStop()" style="padding:10px 4px; border-radius:8px; border:none; background:#7F1D1D; color:#FCA5A5; font-weight:700; font-size:0.85rem;">Stop</button>
          </div>
        </div>
        <script>
          (function() {
            function beep() {
              try {
                const ctx = new (window.AudioContext || window.webkitAudioContext)();
                [0, 0.22].forEach(offset => {
                  const osc = ctx.createOscillator();
                  const gain = ctx.createGain();
                  osc.type = "sine";
                  osc.frequency.value = 880;
                  gain.gain.value = 0.25;
                  osc.connect(gain);
                  gain.connect(ctx.destination);
                  osc.start(ctx.currentTime + offset);
                  osc.stop(ctx.currentTime + offset + 0.15);
                });
              } catch (e) {}
            }
            window.wtStop = function() {
              if (window._wtInterval) clearInterval(window._wtInterval);
              const el = document.getElementById("wt-display");
              if (el) { el.textContent = "00:00"; el.style.color = "#F59E0B"; }
            };
            window.wtStart = function(seconds) {
              if (window._wtInterval) clearInterval(window._wtInterval);
              let left = seconds;
              const render = () => {
                const el = document.getElementById("wt-display");
                if (!el) return;
                const m = String(Math.floor(left / 60)).padStart(2, "0");
                const s = String(left % 60).padStart(2, "0");
                el.textContent = m + ":" + s;
                el.style.color = left <= 5 ? "#22C55E" : "#F59E0B";
              };
              render();
              window._wtInterval = setInterval(() => {
                left -= 1;
                if (left <= 0) {
                  clearInterval(window._wtInterval);
                  const el = document.getElementById("wt-display");
                  if (el) { el.textContent = "BAIGTA!"; el.style.color = "#22C55E"; }
                  beep();
                } else {
                  render();
                }
              }, 1000);
            };
          })();
        </script>
        """,
        unsafe_allow_javascript=True,
    )


# --- UŽKRAUNAM DUOMENIS ---
df_w = load_df("Treniruotes", "treniruotes.csv", WORKOUT_COLS)
df_c = load_df("Savijauta", "savijauta.csv", CHECKIN_COLS)

st.markdown("### 💪 Dirbtuvių treniruotės")

tab_workout, tab_morning, tab_history = st.tabs(
    ["🏋️ Treniruotė", "🌅 Rytas", "📊 Istorija"]
)

# ==========================================
# 1 SKIRTUKAS: TRENIRUOTĖ
# ==========================================
with tab_workout:
    # Ryto būsenos saugiklis viršuje
    if not df_c.empty:
        last_c = df_c.iloc[-1]
        scores = [
            pd.to_numeric(last_c.get("Alkunes", 0), errors="coerce") or 0,
            pd.to_numeric(last_c.get("Kairys_kelis", 0), errors="coerce") or 0,
            pd.to_numeric(last_c.get("Dubens_sonai", 0), errors="coerce") or 0,
        ]
        max_s = int(max(scores))
        last_date = last_c.get("Data", "")
        if max_s >= 5:
            st.error(
                f"🔴 Saugiklis ({last_date}, {max_s}/10): sąnariai jautrūs. Mažink serijas perpus arba ilsėkis."
            )
        elif max_s >= 3:
            st.warning(
                f"🟡 Signalas ({last_date}, {max_s}/10): krūvio nedidink, laikykis to paties lygio."
            )
        else:
            st.success(
                f"🟢 Pasiruošęs ({last_date}, {max_s}/10): dirbk pagal planą, palik 2–3 pakart. rezerve."
            )
    else:
        st.info("Taisyklė: palik 2–3 pakartojimus rezerve. Jokio darbo iki negalėjimo.")

    etapas = st.segmented_control(
        "Etapas",
        options=list(PLANS.keys()),
        default="1–2 sav.",
        label_visibility="collapsed",
        width="stretch",
    )
    if not etapas:
        etapas = "1–2 sav."

    render_mobile_timer()

    exercises = PLANS[etapas]
    total_sets = sum(ex["sets"] for ex in exercises)
    completed_sets = 0
    details_list = []

    # Progreso juostos vieta virš kortelių
    progress_slot = st.empty()

    for ex in exercises:
        with st.container(border=True):
            st.markdown(f"**{ex['name']}**  \n`{ex['target']}`")
            st.caption(ex["tip"])

            last_log = find_last_exercise_log(df_w, ex["name"])
            if last_log:
                st.caption(f"Praeitą kartą: {last_log}")

            set_options = [f"{s} ser." for s in range(1, ex["sets"] + 1)]
            done = st.pills(
                "Serijos",
                options=set_options,
                selection_mode="multi",
                key=f"pills_{etapas}_{ex['id']}",
                label_visibility="collapsed",
            )
            done_count = len(done) if done else 0
            completed_sets += done_count

            rez = st.text_input(
                "Rezultatas",
                value=ex["default"],
                key=f"rez_{etapas}_{ex['id']}",
                label_visibility="collapsed",
                placeholder="Pvz. 20 kg | 6-6-6",
            )

            if done_count > 0:
                details_list.append(f"{ex['name']}: {done_count}/{ex['sets']} [{rez}]")

    progress_slot.progress(
        completed_sets / total_sets if total_sets > 0 else 0.0,
        text=f"Atlikta serijų: {completed_sets} / {total_sets}",
    )

    tren_data = st.date_input("Treniruotės data", value=date.today(), key="w_date")
    pastabos = st.text_input(
        "Pastabos",
        placeholder="Pvz., alkūnės ramios, ant sienos laikiau lengvai",
    )

    if st.button("💾 Baigti ir išsaugoti treniruotę", type="primary", width="stretch"):
        if completed_sets == 0:
            st.warning("Pažymėk bent vieną atliktą seriją.")
        else:
            append_row(
                "Treniruotes",
                "treniruotes.csv",
                {
                    "Data": str(tren_data),
                    "Etapas": etapas,
                    "Serijos": f"{completed_sets}/{total_sets}",
                    "Detales": " | ".join(details_list),
                    "Pastabos": pastabos,
                },
                WORKOUT_COLS,
            )
            st.success("Treniruotė išsaugota!")
            st.rerun()

# ==========================================
# 2 SKIRTUKAS: KITO RYTO TESTAS
# ==========================================
with tab_morning:
    st.caption(
        "Įvertink sustingimą ar maudimą **atsikėlus ryte** (0 = idealu, 10 = stiprus skausmas)."
    )
    ryto_data = st.date_input("Data", value=date.today(), key="c_date")

    alkunes = st.slider("Alkūnių vidinė pusė", 0, 10, 0)
    kelis = st.slider("Kairys kelis", 0, 10, 0)
    dubuo = st.slider("Dubens šonai (klubai)", 0, 10, 0)
    svoris = st.number_input(
        "Svoris ryte, kg (neprivaloma – palik 0, jei nesisvėrei)",
        min_value=0.0,
        max_value=150.0,
        value=0.0,
        step=0.1,
        format="%.1f",
    )

    maks = max(alkunes, kelis, dubuo)
    if maks <= 2:
        st.success("🟢 Žalia šviesa: sąnariai atsistatė gerai, tęsk pagal planą.")
    elif maks <= 4:
        st.warning("🟡 Geltonas signalas: lengvas nuovargis, krūvio nedidink.")
    else:
        st.error("🔴 Raudonas saugiklis: kitą treniruotę mažink serijas perpus arba ilsėkis.")

    ryto_pastaba = st.text_input(
        "Ryto pastaba",
        placeholder="Pvz., miegojau su pagalve tarp kelių, klubai ramūs",
    )

    if st.button("💾 Išsaugoti ryto įvertinimą", type="primary", width="stretch"):
        append_row(
            "Savijauta",
            "savijauta.csv",
            {
                "Data": str(ryto_data),
                "Alkunes": alkunes,
                "Kairys_kelis": kelis,
                "Dubens_sonai": dubuo,
                "Svoris_kg": svoris if svoris > 0 else "",
                "Pastaba": ryto_pastaba,
            },
            CHECKIN_COLS,
        )
        st.success("Ryto savijauta užfiksuota!")
        st.rerun()

# ==========================================
# 3 SKIRTUKAS: ISTORIJA IR PROGRESAS
# ==========================================
with tab_history:
    c1, c2 = st.columns(2)
    c1.metric("Viso treniruočių", len(df_w))
    if not df_c.empty:
        last_max = int(
            max(
                pd.to_numeric(df_c.iloc[-1].get("Alkunes", 0), errors="coerce") or 0,
                pd.to_numeric(df_c.iloc[-1].get("Kairys_kelis", 0), errors="coerce") or 0,
                pd.to_numeric(df_c.iloc[-1].get("Dubens_sonai", 0), errors="coerce") or 0,
            )
        )
        c2.metric("Paskutinis ryto balas", f"{last_max} / 10")
    else:
        c2.metric("Paskutinis ryto balas", "—")

    st.subheader("Sąnarių savijauta rytais")
    if not df_c.empty:
        chart_c = df_c.copy()
        for col in ["Alkunes", "Kairys_kelis", "Dubens_sonai"]:
            chart_c[col] = pd.to_numeric(chart_c[col], errors="coerce")
        st.line_chart(
            chart_c.set_index("Data")[["Alkunes", "Kairys_kelis", "Dubens_sonai"]]
        )

        # Svorio grafikas, jei yra įrašų
        weights = pd.to_numeric(chart_c["Svoris_kg"], errors="coerce").dropna()
        if not weights.empty:
            st.subheader("Svorio dinamika (kg)")
            w_df = chart_c.loc[weights.index, ["Data", "Svoris_kg"]].copy()
            w_df["Svoris_kg"] = weights
            st.line_chart(w_df.set_index("Data")["Svoris_kg"])

        st.dataframe(df_c.iloc[::-1], hide_index=True)
    else:
        st.info("Dar nėra ryto įrašų.")

    st.divider()
    st.subheader("Atliktos treniruotės")
    if not df_w.empty:
        for _, row in df_w.iloc[::-1].head(10).iterrows():
            with st.expander(
                f"📅 {row['Data']} • {row['Etapas']} ({row['Serijos']} ser.)"
            ):
                for item in str(row.get("Detales", "")).split(" | "):
                    if item:
                        st.write(f"• {item}")
                if str(row.get("Pastabos", "")).strip():
                    st.caption(f"Pastaba: {row['Pastabos']}")

        st.download_button(
            "⬇️ Atsisiųsti treniruočių CSV",
            df_w.to_csv(index=False).encode("utf-8"),
            "treniruotes.csv",
            "text/csv",
            width="stretch",
        )
    else:
        st.info("Dar nėra išsaugotų treniruočių.")

    st.divider()
    if has_gsheets_config():
        st.caption("☁️ Duomenys sinchronizuojami su Google Sheets.")
    else:
        st.caption(
            "💾 Veikia vietinis CSV režimas. Keliant į Streamlit Cloud, pridėk Google Sheets raktus į Secrets, kad duomenys neišsitrintų."
        )
