import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from io import BytesIO

from magazyn import generuj_towary, przyjecie, wydanie, suma_i_zerowe

# =========================
# KONFIGURACJA STRONY
# =========================
st.set_page_config(
    page_title="WMS PRO • Enterprise",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================
# CSS - WYSOKI KONTRAST & MODERN UI
# =========================
st.markdown("""
<style>
    :root {
        --bg-main: #0b1120;
        --bg-card: #162033;
        --bg-input: #1e293b;
        --border-subtle: #3b4d6b;
        --text-primary: #f8fafc;
        --text-secondary: #cbd5e1;
        --accent: #38bdf8;
    }

    /* Baza */
    .stApp,
    .stApp [data-testid="stMarkdownContainer"],
    .stApp [data-testid="stMarkdownContainer"] * {
        color: var(--text-primary);
    }
    .stApp {
        background: linear-gradient(135deg, #0b1120 0%, #0f172a 100%);
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Nagłówki */
    h1 {
        color: #ffffff !important;
        font-weight: 800 !important;
        letter-spacing: -0.5px;
    }
    h2, h3 {
        color: #38bdf8 !important;
        font-weight: 700 !important;
    }

    /* Captiony, opisy, etykiety pomocnicze */
    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] *,
    .stTextInput label,
    .stNumberInput label,
    .stTextArea label,
    .stSelectbox label,
    .stMultiSelect label,
    .stRadio label,
    .stSlider label,
    [data-testid="stWidgetLabel"] p {
        color: var(--text-secondary) !important;
        font-weight: 600 !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #0d1526 !important;
        border-right: 1px solid var(--border-subtle) !important;
    }
    [data-testid="stSidebar"] * {
        color: var(--text-primary) !important;
    }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {
        color: #94a3b8 !important;
    }
    [data-testid="stSidebar"] .stRadio label {
        font-weight: 500 !important;
        padding: 4px 0;
    }

    /* Karty metryk (KPI) + delta */
    div[data-testid="stMetric"] {
        background: var(--bg-card) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 14px !important;
        padding: 18px 20px !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.35);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        border-color: var(--accent) !important;
    }
    div[data-testid="stMetric"] [data-testid="stMetricLabel"] * {
        color: #cbd5e1 !important;
        font-size: 0.85rem !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-size: 2rem !important;
        font-weight: 700 !important;
    }
    div[data-testid="stMetricDelta"] svg {
        fill: currentColor !important;
    }

    /* Inputy, textarea, number_input */
    input, textarea {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    input::placeholder, textarea::placeholder {
        color: #94a3b8 !important;
        -webkit-text-fill-color: #94a3b8 !important;
        opacity: 1 !important;
    }
    .stTextInput input,
    .stNumberInput input,
    .stTextArea textarea {
        background-color: var(--bg-input) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 8px !important;
    }
    [data-testid="stNumberInput"] button {
        color: #ffffff !important;
        background-color: #27354d !important;
        border-color: var(--border-subtle) !important;
    }

    /* Selectbox / Dropdown (BaseWeb) */
    div[data-baseweb="select"] > div {
        background-color: var(--bg-input) !important;
        border-color: var(--border-subtle) !important;
        border-radius: 8px !important;
        color: #ffffff !important;
    }
    div[data-baseweb="select"] span {
        color: #ffffff !important;
    }
    ul[role="listbox"],
    div[data-baseweb="popover"] li {
        background-color: #162033 !important;
        color: #f8fafc !important;
    }
    div[data-baseweb="popover"] li:hover {
        background-color: #253856 !important;
    }

    /* File uploader */
    [data-testid="stFileUploaderDropzone"] {
        background-color: var(--bg-input) !important;
        border: 1px dashed #60a5fa !important;
        border-radius: 10px !important;
    }
    [data-testid="stFileUploaderDropzone"] * {
        color: #e2e8f0 !important;
    }

    /* Taby */
    button[data-baseweb="tab"] {
        color: #cbd5e1 !important;
        font-weight: 600 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: var(--accent) !important;
    }

    /* Kontenery z obramowaniem (karty) */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: rgba(22, 32, 51, 0.72);
        border: 1px solid var(--border-subtle);
        border-radius: 14px;
        padding: 10px;
    }

    /* Dataframe & Data Editor */
    [data-testid="stDataFrame"],
    [data-testid="stDataEditor"] {
        border: 1px solid var(--border-subtle) !important;
        border-radius: 12px !important;
        overflow: hidden;
    }
    [data-testid="stDataFrame"] [role="columnheader"],
    [data-testid="stDataEditor"] [role="columnheader"] {
        background-color: #1e293b !important;
        color: #f8fafc !important;
        font-weight: 700 !important;
    }

    /* Alerty / info / warning / error / success */
    [data-testid="stAlert"] {
        background-color: #162033 !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 10px !important;
    }
    [data-testid="stAlert"] * {
        color: #f8fafc !important;
        font-weight: 600 !important;
    }

    /* Przyciski */
    .stButton > button,
    .stDownloadButton > button,
    .stFormSubmitButton > button {
        background-color: #0284c7 !important;
        color: #ffffff !important;
        border: 1px solid #7dd3fc !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        padding: 0.5rem 1rem !important;
        transition: all 0.2s ease;
    }
    .stButton > button:hover,
    .stDownloadButton > button:hover,
    .stFormSubmitButton > button:hover {
        background-color: #0369a1 !important;
        border-color: #bae6fd !important;
        box-shadow: 0 0 12px rgba(56, 189, 248, 0.35);
    }
    .stButton > button:disabled {
        background-color: #1e293b !important;
        color: #94a3b8 !important;
        border-color: #334155 !important;
        box-shadow: none !important;
    }

    /* Divider */
    hr {
        border-color: #334155 !important;
    }
</style>
""", unsafe_allow_html=True)

# =========================
# INICJALIZACJA STANU
# =========================
if "towary" not in st.session_state:
    st.session_state.towary = generuj_towary(seed=42)

if "historia" not in st.session_state:
    st.session_state.historia = []

if "backupy" not in st.session_state:
    st.session_state.backupy = []

if "prog" not in st.session_state:
    st.session_state.prog = 5

# =========================
# FUNKCJE POMOCNICZE
# =========================
def nazwa_kolumny(df):
    for c in ["nazwa", "towar", "produkt", "name", "Nazwa", "Towar"]:
        if c in df.columns:
            return c
    return next(c for c in df.columns if c != "liczba")


def zapisz_historie(typ, produkt, ilosc, przed, po, opis=""):
    st.session_state.historia.insert(0, {
        "Data": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Operacja": typ,
        "Produkt": produkt,
        "Zmiana": ilosc,
        "Stan przed": przed,
        "Stan po": po,
        "Notatka": opis or "-"
    })


def zrob_backup():
    st.session_state.backupy.append(
        st.session_state.towary.copy(deep=True)
    )


def cofnij_operacje():
    if st.session_state.backupy:
        st.session_state.towary = st.session_state.backupy.pop()
        zapisz_historie("UNDO", "SYSTEM", 0, 0, 0, "Przywrócono poprzedni stan")
        return True
    return False


def szukaj_produktu(df, nazwa, kol):
    return df[
        df[kol].astype(str).str.strip().str.casefold()
        == nazwa.strip().casefold()
    ]


def dodaj_status(df_in, prog):
    d = df_in.copy()
    def _stat(x):
        if x == 0:
            return "🔴 BRAK"
        elif x <= prog:
            return "🟡 NISKI"
        return "🟢 OK"
    d["Status"] = d["liczba"].apply(_stat)
    return d


def analiza_abc(df_in):
    d = df_in.copy().sort_values("liczba", ascending=False).reset_index(drop=True)
    total = d["liczba"].sum()
    if total == 0:
        d["Udział %"] = 0.0
        d["Skumulowany %"] = 0.0
        d["Klasa ABC"] = "C (Końcówka)"
        return d
    d["Udział %"] = (d["liczba"] / total) * 100
    d["Skumulowany %"] = d["Udział %"].cumsum()
    def _klasa(cum):
        if cum <= 80:
            return "A (Kluczowe)"
        elif cum <= 95:
            return "B (Średnie)"
        return "C (Końcówka)"
    d["Klasa ABC"] = d["Skumulowany %"].apply(_klasa)
    return d


def generuj_excel(df):
    bufor = BytesIO()
    with pd.ExcelWriter(bufor, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Magazyn")
        pd.DataFrame(st.session_state.historia).to_excel(
            writer, index=False, sheet_name="Historia"
        )
        analiza_abc(df).to_excel(writer, index=False, sheet_name="Analiza ABC")
    return bufor.getvalue()


def styl_wykresu(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15, 23, 42, 0.65)",
        font=dict(color="#f8fafc", size=12),
        xaxis=dict(gridcolor="#334155", linecolor="#475569"),
        yaxis=dict(gridcolor="#334155", linecolor="#475569"),
        margin=dict(t=40, l=20, r=20, b=20),
    )
    return fig


# =========================
# PRZYGOTOWANIE DANYCH
# =========================
df = st.session_state.towary.copy()
kol = nazwa_kolumny(df)
df["liczba"] = pd.to_numeric(df["liczba"], errors="raise").astype(int)

if (df["liczba"] < 0).any():
    st.error("🚨 Wykryto ujemny stan magazynowy! Sprawdź dane.")
    st.stop()

lacznie, zerowe = suma_i_zerowe(df)
niskie_cnt = len(df[(df["liczba"] > 0) & (df["liczba"] <= st.session_state.prog)])

# =========================
# SIDEBAR (MENU)
# =========================
with st.sidebar:
    st.markdown("## 📦 WMS **PRO**")
    st.caption("System Zarządzania Magazynem v2.5")
    st.divider()

    strona = st.radio(
        "NAWIGACJA",
        [
            "🏠 Dashboard",
            "📦 Magazyn & Edycja",
            "📥 Przyjęcie",
            "📤 Wydanie",
            "📊 Analityka ABC",
            "🚨 Alerty & Restock",
            "📜 Historia",
            "⚙️ Administracja"
        ]
    )

    st.divider()
    st.session_state.prog = st.slider(
        "⚠️ Próg alarmowy (szt.)",
        min_value=1, max_value=100,
        value=st.session_state.prog
    )

    st.divider()
    st.markdown("### ⚡ Szybkie akcje")
    if st.button(
        "↩️ Cofnij ostatnią operację",
        use_container_width=True,
        disabled=len(st.session_state.backupy) == 0
    ):
        if cofnij_operacje():
            st.toast("Cofnięto ostatnią zmianę!", icon="↩️")
            st.rerun()

    st.caption(f"Dostępne punkty przywracania: **{len(st.session_state.backupy)}**")


# =========================
# NAGŁÓWEK GŁÓWNY
# =========================
col_h1, col_h2 = st.columns([3, 1])
with col_h1:
    st.title(strona)
with col_h2:
    if zerowe > 0:
        st.error(f"Braki w magazynie: **{zerowe}** poz.")
    elif niskie_cnt > 0:
        st.warning(f"Niskie stany: **{niskie_cnt}** poz.")
    else:
        st.success("Wszystkie stany optymalne")

st.divider()

# =========================
# 1. DASHBOARD
# =========================
if strona == "🏠 Dashboard":
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📦 Łączna liczba sztuk", f"{lacznie:,}".replace(",", " "))
    c2.metric("🗂️ Liczba indeksów (SKU)", len(df))
    c3.metric("🚨 Brak / Niski stan", f"{zerowe} / {niskie_cnt}")
    c4.metric("📈 Średni stan na SKU", round(df["liczba"].mean(), 1) if len(df) else 0)

    st.write("")
    lewa, prawa = st.columns([3, 2])

    with lewa:
        with st.container(border=True):
            st.subheader("TOP 12 produktów wg stanu")
            top = df.nlargest(min(12, len(df)), "liczba")
            fig = px.bar(
                top, x=kol, y="liczba",
                color="liczba",
                color_continuous_scale=["#0284c7", "#38bdf8", "#7dd3fc"],
                text="liczba"
            )
            fig.update_traces(textposition="outside", textfont_color="#f8fafc")
            fig.update_coloraxes(showscale=False)
            st.plotly_chart(styl_wykresu(fig), use_container_width=True)

    with prawa:
        with st.container(border=True):
            st.subheader("Zdrowie magazynu")
            normalne = len(df[df["liczba"] > st.session_state.prog])
            fig = go.Figure(data=[go.Pie(
                labels=["Stan prawidłowy", "Niski stan", "Brak towaru"],
                values=[normalne, niskie_cnt, zerowe],
                hole=0.62,
                marker_colors=["#10b981", "#f59e0b", "#f43f5e"],
                textinfo="value+percent",
                textfont=dict(size=13, color="#f8fafc")
            )])
            fig.update_layout(
                legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5)
            )
            st.plotly_chart(styl_wykresu(fig), use_container_width=True)

    with st.container(border=True):
        st.subheader("🕒 Ostatnie operacje")
        if st.session_state.historia:
            st.dataframe(
                pd.DataFrame(st.session_state.historia[:8]),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Brak wykonanych operacji w tej sesji. Przejdź do Przyjęcia lub Wydania.")

# =========================
# 2. MAGAZYN & EDYCJA
# =========================
elif strona == "📦 Magazyn & Edycja":
    tab_view, tab_edit = st.tabs(["🔎 Przegląd i Filtry", "✏️ Szybka Inwentaryzacja (Edycja na żywo)"])

    with tab_view:
        f1, f2, f3 = st.columns([2, 1, 1])
        szukaj = f1.text_input("🔍 Wyszukaj produkt", placeholder="Wpisz nazwę...")
        filtr = f2.selectbox("Status", ["Wszystkie", "Dostępne (OK)", "Niski stan", "Brak towaru"])
        sort = f3.selectbox("Sortowanie", ["Ilość malejąco", "Ilość rosnąco", "Nazwa A-Z", "Nazwa Z-A"])

        tabela = dodaj_status(df, st.session_state.prog)

        if szukaj:
            tabela = tabela[tabela[kol].astype(str).str.contains(szukaj, case=False, na=False)]
        if filtr == "Dostępne (OK)":
            tabela = tabela[tabela["liczba"] > st.session_state.prog]
        elif filtr == "Niski stan":
            tabela = tabela[(tabela["liczba"] > 0) & (tabela["liczba"] <= st.session_state.prog)]
        elif filtr == "Brak towaru":
            tabela = tabela[tabela["liczba"] == 0]

        if sort == "Nazwa A-Z":
            tabela = tabela.sort_values(kol)
        elif sort == "Nazwa Z-A":
            tabela = tabela.sort_values(kol, ascending=False)
        elif sort == "Ilość rosnąco":
            tabela = tabela.sort_values("liczba")
        else:
            tabela = tabela.sort_values("liczba", ascending=False)

        max_val = int(df["liczba"].max()) if len(df) and df["liczba"].max() > 0 else 100

        st.dataframe(
            tabela,
            use_container_width=True,
            hide_index=True,
            column_config={
                "liczba": st.column_config.ProgressColumn(
                    "Stan magazynowy",
                    format="%d szt.",
                    min_value=0,
                    max_value=max_val,
                ),
                "Status": st.column_config.TextColumn("Status"),
            }
        )

        d1, d2 = st.columns(2)
        d1.download_button(
            "⬇️ Eksportuj do CSV",
            tabela.to_csv(index=False).encode("utf-8-sig"),
            "magazyn.csv", "text/csv", use_container_width=True
        )
        d2.download_button(
            "⬇️ Eksportuj Pełny Raport Excel (.xlsx)",
            generuj_excel(df),
            "wms_raport.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

    with tab_edit:
        st.info("Zmień wartości w kolumnie **liczba** bezpośrednio w tabeli i kliknij **Zapisz korekty**.")
        edytowana = st.data_editor(
            df.sort_values(kol).reset_index(drop=True),
            use_container_width=True,
            hide_index=True,
            disabled=[kol],
            column_config={
                "liczba": st.column_config.NumberColumn("Nowy stan", min_value=0, step=1, required=True)
            }
        )
        if st.button("💾 Zapisz korekty inwentaryzacyjne", type="primary"):
            stare = df.sort_values(kol).reset_index(drop=True)
            roznice = edytowana[edytowana["liczba"] != stare["liczba"]]
            if roznice.empty:
                st.warning("Nie wykryto żadnych zmian.")
            else:
                zrob_backup()
                for idx, row in roznice.iterrows():
                    nazwa_p = row[kol]
                    przed = int(stare.loc[idx, "liczba"])
                    po = int(row["liczba"])
                    zapisz_historie("KOREKTA", nazwa_p, po - przed, przed, po, "Inwentaryzacja ręczna")
                st.session_state.towary = edytowana.copy()
                st.success(f"Zaktualizowano {len(roznice)} pozycji!")
                st.rerun()

# =========================
# 3. PRZYJĘCIE
# =========================
elif strona == "📥 Przyjęcie":
    st.markdown("Wybierz istniejący produkt z listy albo wpisz nazwę nowego, aby dodać go do magazynu.")

    tryb = st.radio("Tryb przyjęcia", ["Istniejący produkt", "Nowy produkt"], horizontal=True)

    with st.form("formularz_przyjecia"):
        if tryb == "Istniejący produkt":
            lista_prod = sorted(df[kol].astype(str).tolist())
            produkt = st.selectbox("Wybierz produkt", lista_prod)
        else:
            produkt = st.text_input("Nazwa nowego produktu", placeholder="np. Paleta Euro")

        c1, c2 = st.columns(2)
        ilosc = c1.number_input("Ilość do przyjęcia", min_value=1, value=10, step=1)
        opis = c2.text_input("Nr dokumentu / Notatka", placeholder="np. PZ/2026/04/01")

        zatwierdz = st.form_submit_button("✅ ZAKSIĘGUJ PRZYJĘCIE", use_container_width=True)

    if zatwierdz:
        if not produkt or not produkt.strip():
            st.error("Podaj nazwę produktu.")
        else:
            try:
                przed_df = szukaj_produktu(st.session_state.towary, produkt, kol)
                przed = int(przed_df.iloc[0]["liczba"]) if not przed_df.empty else 0

                zrob_backup()
                nowe = przyjecie(st.session_state.towary, produkt.strip(), int(ilosc))
                st.session_state.towary = nowe

                po_df = szukaj_produktu(nowe, produkt, kol)
                po = int(po_df.iloc[0]["liczba"])

                zapisz_historie("PRZYJĘCIE", produkt.strip(), int(ilosc), przed, po, opis)
                st.success(f"Przyjęto **+{ilosc} szt.** produktu **{produkt.strip()}**!")
                st.metric("Aktualny stan", f"{po} szt.", delta=f"+{ilosc}")
            except ValueError as blad:
                st.error(str(blad))

# =========================
# 4. WYDANIE
# =========================
elif strona == "📤 Wydanie":
    lista_dostepnych = sorted(df[df["liczba"] > 0][kol].astype(str).tolist())

    if not lista_dostepnych:
        st.error("Magazyn jest całkowicie pusty – nie ma czego wydać.")
    else:
        with st.form("formularz_wydania"):
            produkt = st.selectbox("Wybierz produkt do wydania", lista_dostepnych)
            c1, c2 = st.columns(2)
            ilosc = c1.number_input("Ilość do wydania", min_value=1, value=1, step=1)
            opis = c2.text_input("Nr dokumentu / Odbiorca", placeholder="np. WZ/2026/04/12")

            zatwierdz = st.form_submit_button("🚚 ZAKSIĘGUJ WYDANIE", use_container_width=True)

        if zatwierdz:
            try:
                przed_df = szukaj_produktu(st.session_state.towary, produkt, kol)
                przed = int(przed_df.iloc[0]["liczba"])

                zrob_backup()
                nowe = wydanie(st.session_state.towary, produkt.strip(), int(ilosc))
                st.session_state.towary = nowe

                po_df = szukaj_produktu(nowe, produkt, kol)
                po = int(po_df.iloc[0]["liczba"])

                zapisz_historie("WYDANIE", produkt.strip(), -int(ilosc), przed, po, opis)
                st.success(f"Wydano **{ilosc} szt.** produktu **{produkt.strip()}**!")
                st.metric("Pozostały stan", f"{po} szt.", delta=f"-{ilosc}")

                if po == 0:
                    st.error("🚨 Produkt został całkowicie wyczerpany!")
                elif po <= st.session_state.prog:
                    st.warning("⚠️ Uwaga: produkt spadł poniżej progu alarmowego!")
            except ValueError as blad:
                st.error(str(blad))

# =========================
# 5. ANALITYKA ABC (PARETO)
# =========================
elif strona == "📊 Analityka ABC":
    df_abc = analiza_abc(df)

    c1, c2, c3 = st.columns(3)
    c1.metric("Klasa A (80% zapasu)", f"{len(df_abc[df_abc['Klasa ABC'].str.startswith('A')])} SKU")
    c2.metric("Klasa B (15% zapasu)", f"{len(df_abc[df_abc['Klasa ABC'].str.startswith('B')])} SKU")
    c3.metric("Klasa C (5% zapasu)", f"{len(df_abc[df_abc['Klasa ABC'].str.startswith('C')])} SKU")

    with st.container(border=True):
        st.subheader("Wykres Pareto (Analiza ABC)")
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=df_abc[kol], y=df_abc["liczba"],
            name="Ilość (szt.)", marker_color="#38bdf8"
        ))
        fig.add_trace(go.Scatter(
            x=df_abc[kol], y=df_abc["Skumulowany %"],
            name="Udział skumulowany %", yaxis="y2",
            line=dict(color="#f59e0b", width=3), mode="lines+markers"
        ))
        fig.update_layout(
            yaxis2=dict(
                title="Skumulowany %", overlaying="y", side="right",
                range=[0, 105], showgrid=False, color="#f59e0b"
            ),
            legend=dict(orientation="h", y=1.12)
        )
        st.plotly_chart(styl_wykresu(fig), use_container_width=True)

    col_l, col_p = st.columns(2)
    with col_l:
        with st.container(border=True):
            st.subheader("Mapa ciepła magazynu (Treemap)")
            fig_tree = px.treemap(
                df_abc[df_abc["liczba"] > 0],
                path=["Klasa ABC", kol],
                values="liczba",
                color="liczba",
                color_continuous_scale="Tealgrn"
            )
            st.plotly_chart(styl_wykresu(fig_tree), use_container_width=True)

    with col_p:
        with st.container(border=True):
            st.subheader("Rozkład ilościowy (Histogram)")
            fig_hist = px.histogram(df, x="liczba", nbins=15, color_discrete_sequence=["#10b981"])
            st.plotly_chart(styl_wykresu(fig_hist), use_container_width=True)

# =========================
# 6. ALERTY & RESTOCK
# =========================
elif strona == "🚨 Alerty & Restock":
    cel = st.session_state.prog * 2
    alerty = df[df["liczba"] <= st.session_state.prog].copy()

    if alerty.empty:
        st.success("🎉 Świetna robota! Wszystkie produkty są powyżej progu alarmowego.")
    else:
        alerty["Docelowy stan"] = cel
        alerty["Do zamówienia"] = (cel - alerty["liczba"]).clip(lower=1)
        alerty = alerty.sort_values("liczba")

        c1, c2, c3 = st.columns(3)
        c1.metric("Pozycje alarmowe", len(alerty))
        c2.metric("Sugerowany cel uzupełnienia", f"{cel} szt.")
        c3.metric("Łącznie do zamówienia", f"{alerty['Do zamówienia'].sum()} szt.")

        st.dataframe(dodaj_status(alerty, st.session_state.prog), use_container_width=True, hide_index=True)

        b1, b2 = st.columns(2)
        b1.download_button(
            "📄 Pobierz listę zakupową (CSV)",
            alerty.to_csv(index=False).encode("utf-8-sig"),
            "zamowienie_dostawca.csv", "text/csv", use_container_width=True
        )
        if b2.button("⚡ AUTO-RESTOCK (Uzupełnij wszystko w systemie)", use_container_width=True):
            zrob_backup()
            nowe_df = st.session_state.towary.copy()
            for _, row in alerty.iterrows():
                nazwa_p = row[kol]
                brakuje = int(row["Do zamówienia"])
                przed = int(row["liczba"])
                nowe_df = przyjecie(nowe_df, nazwa_p, brakuje)
                zapisz_historie("AUTO-RESTOCK", nazwa_p, brakuje, przed, przed + brakuje, "Uzupełnienie do celu")
            st.session_state.towary = nowe_df
            st.success("Uzupełniono wszystkie brakujące stany!")
            st.rerun()

# =========================
# 7. HISTORIA
# =========================
elif strona == "📜 Historia":
    if st.session_state.historia:
        h = pd.DataFrame(st.session_state.historia)
        rodzaje = ["Wszystkie"] + sorted(h["Operacja"].unique().tolist())
        wybor = st.selectbox("Filtruj po typie operacji", rodzaje)
        if wybor != "Wszystkie":
            h = h[h["Operacja"] == wybor]

        st.dataframe(h, use_container_width=True, hide_index=True)
        st.download_button(
            "⬇️ Pobierz log historii (CSV)",
            h.to_csv(index=False).encode("utf-8-sig"),
            "historia_wms.csv", "text/csv"
        )
    else:
        st.info("Historia operacji jest pusta.")

# =========================
# 8. ADMINISTRACJA
# =========================
elif strona == "⚙️ Administracja":
    c1, c2, c3 = st.columns(3)
    c1.metric("Produkty w bazie", len(df))
    c2.metric("Zapisane logi", len(st.session_state.historia))
    c3.metric("Backupy w RAM", len(st.session_state.backupy))

    col_a, col_b = st.columns(2)
    with col_a:
        with st.container(border=True):
            st.subheader("💾 Kopie zapasowe")
            if st.button("Utwórz ręczny backup", use_container_width=True):
                zrob_backup()
                st.success("Utworzono punkt przywracania.")
            if st.session_state.backupy:
                ostatni = st.session_state.backupy[-1]
                st.download_button(
                    "⬇️ Pobierz najnowszy backup (CSV)",
                    ostatni.to_csv(index=False).encode("utf-8-sig"),
                    "backup_wms.csv", "text/csv", use_container_width=True
                )
            if st.button("🗑️ Wyczyść historię operacji", use_container_width=True):
                st.session_state.historia = []
                st.success("Wyczyszczono historię.")

    with col_b:
        with st.container(border=True):
            st.subheader("📤 Import z pliku CSV")
            plik = st.file_uploader("Wgraj plik CSV", type=["csv"])
            if plik is not None:
                try:
                    import_df = pd.read_csv(plik)
                    st.dataframe(import_df.head(5), use_container_width=True)
                    if st.button("ZASTĄP CAŁY MAGAZYN", type="primary", use_container_width=True):
                        import_kol = nazwa_kolumny(import_df)
                        import_df["liczba"] = pd.to_numeric(import_df["liczba"], errors="raise")
                        if (
                            import_df["liczba"].isna().any()
                            or (import_df["liczba"] < 0).any()
                            or (import_df["liczba"] % 1 != 0).any()
                            or import_df[import_kol].isna().any()
                            or import_df[import_kol].duplicated().any()
                        ):
                            raise ValueError("Plik CSV zawiera błędy lub duplikaty.")
                        zrob_backup()
                        st.session_state.towary = import_df.copy()
                        st.success("Magazyn zaktualizowany z CSV!")
                        st.rerun()
                except Exception as blad:
                    st.error(f"Błąd importu: {blad}")

# =========================
# STOPKA
# =========================
st.divider()
st.markdown("""
<div style="text-align:center; padding:12px; color:#64748b; font-size:0.85rem;">
    📦 <b style="color:#38bdf8;">WMS PRO ENTERPRISE</b> • Modern UI & Analytics • Python + Streamlit + Plotly
</div>
""", unsafe_allow_html=True)
