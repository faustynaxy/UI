
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from io import BytesIO

from magazyn import generuj_towary, przyjecie, wydanie, suma_i_zerowe

st.set_page_config(
    page_title="WMS PRO",
    page_icon="📦",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #0e1117;
    color: white;
}
[data-testid="stSidebar"] {
    background: #151a23;
}
div[data-testid="stMetric"] {
    background: #1b2635;
    border: 1px solid #34465d;
    padding: 15px;
    border-radius: 12px;
}
h1, h2, h3 {
    color: #58a6ff;
}
</style>
""", unsafe_allow_html=True)

# =========================
# INICJALIZACJA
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
# FUNKCJE
# =========================

def nazwa_kolumny(df):
    for c in ["nazwa", "towar", "produkt", "name", "Nazwa", "Towar"]:
        if c in df.columns:
            return c
    return next(c for c in df.columns if c != "liczba")


def historia(typ, produkt, ilosc, przed, po):
    st.session_state.historia.insert(0, {
        "Data": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Operacja": typ,
        "Produkt": produkt,
        "Ilość": ilosc,
        "Stan przed": przed,
        "Stan po": po
    })


def backup():
    st.session_state.backupy.append(
        st.session_state.towary.copy(deep=True)
    )


def szukaj_produktu(df, nazwa, kol):
    return df[
        df[kol].astype(str).str.strip().str.casefold()
        == nazwa.strip().casefold()
    ]


def excel(df):
    bufor = BytesIO()
    with pd.ExcelWriter(bufor, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Magazyn")
        pd.DataFrame(st.session_state.historia).to_excel(
            writer, index=False, sheet_name="Historia"
        )
    return bufor.getvalue()


# =========================
# NAGŁÓWEK
# =========================

st.title("📦 WMS PRO")
st.caption("Zaawansowany system zarządzania magazynem")
st.divider()

# =========================
# MENU
# =========================

strona = st.sidebar.radio(
    "MENU GŁÓWNE",
    [
        "🏠 Dashboard",
        "📦 Magazyn",
        "📥 Przyjęcie",
        "📤 Wydanie",
        "📊 Analityka",
        "📜 Historia",
        "🚨 Alerty",
        "⚙️ Administracja"
    ]
)

st.session_state.prog = st.sidebar.slider(
    "Próg alarmowy",
    1, 100,
    st.session_state.prog
)

# =========================
# DANE
# =========================

df = st.session_state.towary.copy()
kol = nazwa_kolumny(df)
df["liczba"] = pd.to_numeric(df["liczba"], errors="raise").astype(int)

if (df["liczba"] < 0).any():
    st.error("Wykryto nieprawidłowy stan magazynowy.")
    st.stop()

lacznie, zerowe = suma_i_zerowe(df)

# =========================
# DASHBOARD
# =========================

if strona == "🏠 Dashboard":

    st.header("📊 Centrum dowodzenia")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("📦 Łączna liczba sztuk", lacznie)
    c2.metric("🗂️ Liczba produktów", len(df))
    c3.metric("🚨 Produkty wyczerpane", zerowe)
    c4.metric("📈 Średni stan", round(df["liczba"].mean(), 2))

    st.divider()

    lewa, prawa = st.columns(2)

    with lewa:
        st.subheader("TOP 15 produktów")
        top = df.nlargest(min(15, len(df)), "liczba")
        fig = px.bar(
            top,
            x=kol,
            y="liczba",
            color="liczba",
            color_continuous_scale="Blues",
            template="plotly_dark"
        )
        st.plotly_chart(fig, use_container_width=True)

    with prawa:
        st.subheader("Struktura magazynu")
        normalne = len(df[df["liczba"] > st.session_state.prog])
        niskie = len(df[
            (df["liczba"] > 0) &
            (df["liczba"] <= st.session_state.prog)
        ])
        puste = len(df[df["liczba"] == 0])

        fig = go.Figure(data=[go.Pie(
            labels=["Stan prawidłowy", "Niski stan", "Brak towaru"],
            values=[normalne, niskie, puste],
            hole=0.55
        )])
        fig.update_layout(template="plotly_dark")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Ostatnie operacje")

    if st.session_state.historia:
        st.dataframe(
            pd.DataFrame(st.session_state.historia[:10]),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Brak wykonanych operacji.")

# =========================
# MAGAZYN
# =========================

elif strona == "📦 Magazyn":

    st.header("📦 Magazyn")

    szukaj = st.text_input("🔍 Wyszukaj produkt")

    filtr = st.selectbox(
        "Filtr",
        ["Wszystkie", "Dostępne", "Niski stan", "Puste"]
    )

    tabela = df.copy()

    if szukaj:
        tabela = tabela[
            tabela[kol].astype(str).str.contains(
                szukaj, case=False, na=False
            )
        ]

    if filtr == "Dostępne":
        tabela = tabela[tabela["liczba"] > st.session_state.prog]

    elif filtr == "Niski stan":
        tabela = tabela[
            (tabela["liczba"] > 0) &
            (tabela["liczba"] <= st.session_state.prog)
        ]

    elif filtr == "Puste":
        tabela = tabela[tabela["liczba"] == 0]

    sort = st.selectbox(
        "Sortowanie",
        ["Nazwa A-Z", "Nazwa Z-A", "Ilość rosnąco", "Ilość malejąco"]
    )

    if sort == "Nazwa A-Z":
        tabela = tabela.sort_values(kol)
    elif sort == "Nazwa Z-A":
        tabela = tabela.sort_values(kol, ascending=False)
    elif sort == "Ilość rosnąco":
        tabela = tabela.sort_values("liczba")
    else:
        tabela = tabela.sort_values("liczba", ascending=False)

    st.dataframe(
        tabela,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Pobierz CSV",
        tabela.to_csv(index=False).encode("utf-8-sig"),
        "magazyn.csv",
        "text/csv"
    )

    st.download_button(
        "⬇️ Pobierz Excel",
        excel(tabela),
        "magazyn.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

# =========================
# PRZYJĘCIE
# =========================

elif strona == "📥 Przyjęcie":

    st.header("📥 Przyjęcie towaru")

    with st.form("formularz_przyjecia"):

        produkt = st.text_input("Nazwa produktu")
        ilosc = st.number_input("Ilość", min_value=1, value=1)
        opis = st.text_area("Opis operacji")

        zatwierdz = st.form_submit_button("ZAKSIĘGUJ PRZYJĘCIE")

    if zatwierdz:

        if not produkt.strip():
            st.error("Wpisz nazwę produktu.")
        else:
            try:
                przed_df = szukaj_produktu(
                    st.session_state.towary, produkt, kol
                )

                przed = (
                    int(przed_df.iloc[0]["liczba"])
                    if not przed_df.empty else 0
                )

                backup()

                nowe = przyjecie(
                    st.session_state.towary,
                    produkt.strip(),
                    int(ilosc)
                )

                st.session_state.towary = nowe

                po_df = szukaj_produktu(nowe, produkt, kol)
                po = int(po_df.iloc[0]["liczba"])

                historia("PRZYJĘCIE", produkt, int(ilosc), przed, po)

                st.success(f"Przyjęto {ilosc} sztuk produktu {produkt}!")
                st.balloons()
                st.metric("Aktualny stan", po, delta=f"+{ilosc}")

            except ValueError as blad:
                st.error(str(blad))

# =========================
# WYDANIE
# =========================

elif strona == "📤 Wydanie":

    st.header("📤 Wydanie towaru")

    with st.form("formularz_wydania"):

        produkt = st.text_input("Nazwa produktu")
        ilosc = st.number_input("Ilość", min_value=1, value=1)

        zatwierdz = st.form_submit_button("ZAKSIĘGUJ WYDANIE")

    if zatwierdz:

        if not produkt.strip():
            st.error("Wpisz nazwę produktu.")
        else:
            try:
                przed_df = szukaj_produktu(
                    st.session_state.towary, produkt, kol
                )

                if przed_df.empty:
                    raise ValueError("Produkt nie istnieje.")

                przed = int(przed_df.iloc[0]["liczba"])

                backup()

                nowe = wydanie(
                    st.session_state.towary,
                    produkt.strip(),
                    int(ilosc)
                )

                st.session_state.towary = nowe

                po_df = szukaj_produktu(nowe, produkt, kol)
                po = int(po_df.iloc[0]["liczba"])

                historia("WYDANIE", produkt, int(ilosc), przed, po)

                st.success(f"Wydano {ilosc} sztuk produktu {produkt}!")
                st.metric("Pozostały stan", po, delta=f"-{ilosc}")

                if po <= st.session_state.prog:
                    st.warning("Niski stan magazynowy!")

            except ValueError as blad:
                st.error(str(blad))

# =========================
# ANALITYKA
# =========================

elif strona == "📊 Analityka":

    st.header("📊 Analityka magazynowa")

    c1, c2, c3 = st.columns(3)

    c1.metric("Największy stan", int(df["liczba"].max()) if len(df) else 0)
    c2.metric("Najmniejszy stan", int(df["liczba"].min()) if len(df) else 0)
    c3.metric("Średnia", round(df["liczba"].mean(), 2) if len(df) else 0)

    st.subheader("Histogram stanów")

    fig = px.histogram(
        df,
        x="liczba",
        nbins=20,
        template="plotly_dark",
        color_discrete_sequence=["#58a6ff"]
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Największe zapasy")

    top = df.nlargest(min(10, len(df)), "liczba")

    fig = px.bar(
        top,
        x="liczba",
        y=kol,
        orientation="h",
        template="plotly_dark",
        color="liczba"
    )

    st.plotly_chart(fig, use_container_width=True)

# =========================
# HISTORIA
# =========================

elif strona == "📜 Historia":

    st.header("📜 Historia operacji")

    if st.session_state.historia:

        h = pd.DataFrame(st.session_state.historia)

        rodzaj = st.selectbox(
            "Rodzaj operacji",
            ["Wszystkie", "PRZYJĘCIE", "WYDANIE"]
        )

        if rodzaj != "Wszystkie":
            h = h[h["Operacja"] == rodzaj]

        st.dataframe(
            h,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Pobierz historię",
            h.to_csv(index=False).encode("utf-8-sig"),
            "historia.csv",
            "text/csv"
        )

    else:
        st.info("Historia jest pusta.")

# =========================
# ALERTY
# =========================

elif strona == "🚨 Alerty":

    st.header("🚨 Alerty magazynowe")

    alerty = df[
        df["liczba"] <= st.session_state.prog
    ]

    st.metric("Liczba alertów", len(alerty))

    if alerty.empty:
        st.success("Wszystkie produkty mają odpowiedni stan.")
    else:
        st.warning("Wykryto produkty wymagające uzupełnienia.")
        st.dataframe(
            alerty,
            use_container_width=True,
            hide_index=True
        )

# =========================
# ADMINISTRACJA
# =========================

elif strona == "⚙️ Administracja":

    st.header("⚙️ Administracja")

    c1, c2, c3 = st.columns(3)

    c1.metric("Produkty", len(df))
    c2.metric("Operacje", len(st.session_state.historia))
    c3.metric("Backupy", len(st.session_state.backupy))

    st.subheader("Kopie zapasowe")

    if st.button("Utwórz backup"):
        backup()
        st.success("Utworzono kopię zapasową.")

    for i, dane in enumerate(st.session_state.backupy):

        st.download_button(
            f"Pobierz backup {i + 1}",
            dane.to_csv(index=False).encode("utf-8-sig"),
            f"backup_{i + 1}.csv",
            "text/csv",
            key=f"backup_{i}"
        )

    st.divider()

    st.subheader("Import CSV")

    plik = st.file_uploader("Wybierz plik CSV", type=["csv"])

    if plik is not None:

        try:
            import_df = pd.read_csv(plik)

            st.dataframe(import_df, use_container_width=True)

            if st.button("ZASTĄP MAGAZYN"):

                import_kol = nazwa_kolumny(import_df)

                import_df["liczba"] = pd.to_numeric(
                    import_df["liczba"],
                    errors="raise"
                )

                if (
                    import_df["liczba"].isna().any()
                    or (import_df["liczba"] < 0).any()
                    or (import_df["liczba"] % 1 != 0).any()
                    or import_df[import_kol].isna().any()
                    or import_df[import_kol].astype(str).str.strip().eq("").any()
                    or import_df[import_kol].duplicated().any()
                ):
                    raise ValueError("Nieprawidłowe dane CSV.")

                backup()
                st.session_state.towary = import_df.copy()
                st.success("Magazyn został zaimportowany.")
                st.rerun()

        except Exception as blad:
            st.error(f"Błąd importu: {blad}")

    st.divider()

    if st.button("Wyczyść historię"):
        st.session_state.historia = []
        st.success("Historia wyczyszczona.")

# =========================
# STOPKA
# =========================

st.divider()

st.markdown("""
<div style="text-align:center; padding:20px; color:#77869b;">
    📦 <b>WMS PRO</b><br>
    Warehouse Management System<br>
    Python + Streamlit + Pandas + Plotly
</div>
""", unsafe_allow_html=True)
