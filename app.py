from datetime import datetime
import streamlit as st
from magazyn import (
    generuj_towary,
    przyjecie,
    wydanie,
    niski_stan,
    wzbogac_o_status,
)

PROG_NISKIEGO_STANU = 10

st.set_page_config(page_title="Magazyn – Etap 1", layout="centered")
st.title("📦 Prosty system magazynowy")
st.caption("Etap 1/3 – dane wyłącznie w pamięci sesji (bez zapisu do pliku).")

# Inicjalizacja stanu sesji tylko raz
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)
if "historia" not in st.session_state:
    st.session_state["historia"] = []

# Szybkie podpowiedzi nazw (nie blokują wpisania nowego towaru)
dostepne_nazwy = st.session_state["towary"]["nazwa"].tolist()
wybrana_podpowiedz = st.selectbox(
    "Szybki wybór istniejącego towaru (opcjonalnie)",
    options=[""] + dostepne_nazwy,
    format_func=lambda x: "— wpisz ręcznie lub wybierz —" if x == "" else x,
)

with st.form("formularz_operacji", clear_on_submit=True):
    st.subheader("Zarejestruj operację")
    nazwa = st.text_input("Towar", value=wybrana_podpowiedz, placeholder="np. Filtr oleju")
    ilosc = st.number_input("Ilość", min_value=1, value=1, step=1)
    operacja = st.radio("Rodzaj operacji", ["Przyjęcie", "Wydanie"], horizontal=True)
    zatwierdz = st.form_submit_button("Wykonaj")

if zatwierdz:
    nazwa_czysta = nazwa.strip()
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], nazwa_czysta, int(ilosc)
            )
            komunikat = f"Przyjęto {int(ilosc)} szt. towaru „{nazwa_czysta}”."
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], nazwa_czysta, int(ilosc)
            )
            komunikat = f"Wydano {int(ilosc)} szt. towaru „{nazwa_czysta}”."

        st.session_state["historia"].insert(
            0,
            {
                "czas": datetime.now().strftime("%H:%M:%S"),
                "typ": operacja,
                "towar": nazwa_czysta,
                "ilosc": int(ilosc),
            },
        )
        st.success(komunikat)
    except ValueError as e:
        st.error(str(e))

# KPI
df = st.session_state["towary"]
niskie = niski_stan(df, prog=PROG_NISKIEGO_STANU)

k1, k2, k3 = st.columns(3)
k1.metric("Pozycje (SKU)", len(df))
k2.metric("Łącznie sztuk", int(df["liczba"].sum()))
k3.metric(f"Niski stan (≤ {PROG_NISKIEGO_STANU})", len(niskie))

# Filtry i tabela
st.subheader("Aktualny stan magazynu")
f1, f2 = st.columns([2, 1])
szukaj = f1.text_input("Szukaj po nazwie", placeholder="np. filtr").strip().lower()
tylko_niski = f2.checkbox(f"Tylko ≤ {PROG_NISKIEGO_STANU} szt.")

df_widok = niski_stan(df, prog=PROG_NISKIEGO_STANU) if tylko_niski else df.copy()
if szukaj:
    df_widok = df_widok[df_widok["nazwa"].str.lower().str.contains(szukaj, na=False)]

st.dataframe(
    wzbogac_o_status(df_widok, prog=PROG_NISKIEGO_STANU),
    use_container_width=True,
    hide_index=True,
)

# Historia w pamięci sesji + reset
with st.expander("Historia operacji w tej sesji"):
    if st.session_state["historia"]:
        st.dataframe(st.session_state["historia"], use_container_width=True, hide_index=True)
    else:
        st.caption("Brak zarejestrowanych operacji w tej sesji.")

if st.button("Resetuj sesję (przywróć stan początkowy)"):
    st.session_state["towary"] = generuj_towary(seed=42)
    st.session_state["historia"] = []
    st.rerun()
