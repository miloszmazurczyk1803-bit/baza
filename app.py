import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie, niski_stan

st.set_page_config(page_title="Magazyn – Etap 1", layout="centered")
st.title("📦 Prosty system magazynowy")
st.caption("Etap 1/3 – dane przechowywane wyłącznie w pamięci sesji (bez zapisu do pliku).")

# Generujemy dane tylko raz na sesję
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Formularz operacji magazynowych
with st.form("formularz_operacji", clear_on_submit=True):
    st.subheader("Zarejestruj operację")
    nazwa = st.text_input("Towar", placeholder="np. Filtr oleju")
    ilosc = st.number_input("Ilość", min_value=1, value=1, step=1)
    operacja = st.radio("Rodzaj operacji", ["Przyjęcie", "Wydanie"], horizontal=True)
    zatwierdz = st.form_submit_button("Wykonaj")

if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], nazwa, int(ilosc)
            )
            st.success(f"Przyjęto {int(ilosc)} szt. towaru „{nazwa.strip()}”.")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], nazwa, int(ilosc)
            )
            st.success(f"Wydano {int(ilosc)} szt. towaru „{nazwa.strip()}”.")
    except ValueError as e:
        st.error(str(e))

# Podsumowanie i tabela stanów
df = st.session_state["towary"]
col1, col2 = st.columns(2)
col1.metric("Liczba pozycji (SKU)", len(df))
col2.metric("Łączna liczba sztuk", int(df["liczba"].sum()))

st.subheader("Aktualny stan magazynu")
tylko_niski_stan = st.checkbox("Pokaż tylko towary z niskim stanem (≤ 10 szt.)")

if tylko_niski_stan:
    st.dataframe(niski_stan(df, prog=10), use_container_width=True, hide_index=True)
else:
    st.dataframe(df, use_container_width=True, hide_index=True)
