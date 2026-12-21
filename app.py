import streamlit as st
from magazyn import generuj_towary, przyjecie, suma_i_zerowe, wydanie

st.set_page_config(page_title="Magazyn – wariant B", page_icon="📦")
st.title("Ewidencja magazynowa (pamięć sesji)")

if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

with st.form("form_magazyn", clear_on_submit=True):
    nazwa_towaru = st.text_input("Towar")
    ilosc_sztuk = st.number_input("Ilość", min_value=1, value=1, step=1)
    tryb = st.selectbox("Przyjęcie / Wydanie", options=["Przyjęcie", "Wydanie"])
    wyslij = st.form_submit_button("Zatwierdź")

if wyslij:
    try:
        tabela_obecna = st.session_state["towary"]
        if tryb == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                tabela_obecna, nazwa_towaru, int(ilosc_sztuk)
            )
            st.success(f"Zaksięgowano przyjęcie: {nazwa_towaru.strip()} (+{int(ilosc_sztuk)}).")
        else:
            st.session_state["towary"] = wydanie(
                tabela_obecna, nazwa_towaru, int(ilosc_sztuk)
            )
            st.success(f"Zaksięgowano wydanie: {nazwa_towaru.strip()} (-{int(ilosc_sztuk)}).")
    except ValueError as blad:
        st.error(str(blad))

lacznie, zerowe = suma_i_zerowe(st.session_state["towary"])
kol1, kol2 = st.columns(2)
kol1.metric("Łączna liczba sztuk", lacznie)
kol2.metric("Pozycje wyczerpane (0 szt.)", zerowe)

ukryj_zera = st.checkbox("Ukryj pozycje ze stanem 0", value=False)
df_do_pokazania = st.session_state["towary"].copy()
if ukryj_zera:
    df_do_pokazania = df_do_pokazania[df_do_pokazania["liczba"] > 0]

st.dataframe(df_do_pokazania, use_container_width=True, hide_index=True)
