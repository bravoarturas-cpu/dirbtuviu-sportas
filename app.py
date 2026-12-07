import os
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
