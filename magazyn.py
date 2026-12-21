import random
import pandas as pd


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Tworzy początkowy stan magazynu (powtarzalny dzięki seed)."""
    rng = random.Random(seed)
    domyslne_nazwy = [
        "Filtr oleju",
        "Klocki hamulcowe",
        "Tarcza hamulcowa",
        "Świeca zapłonowa",
        "Akumulator 60Ah",
        "Pasek rozrządu",
        "Płyn chłodniczy 5L",
    ]
    dane = {
        "nazwa": domyslne_nazwy,
        "liczba": [rng.randint(5, 30) for _ in domyslne_nazwy],
    }
    return pd.DataFrame(dane)


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Dodaje n sztuk towaru. Zwraca nowy DataFrame."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n < 1:
        raise ValueError("Ilość musi być większa lub równa 1.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if maska.any():
        # Bezpieczne przypisanie przez .loc (bez chained assignment)
        indeks = nowy_df.index[maska][0]
        nowy_df.loc[indeks, "liczba"] = int(nowy_df.loc[indeks, "liczba"]) + int(n)
    else:
        nowy_wiersz = pd.DataFrame({"nazwa": [nazwa_czysta], "liczba": [int(n)]})
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Wydaje n sztuk towaru. Zgłasza ValueError przy braku towaru lub zbyt małym stanie."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n < 1:
        raise ValueError("Ilość musi być większa lub równa 1.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if not maska.any():
        raise ValueError(f"Towaru '{nazwa_czysta}' nie ma w magazynie.")

    indeks = nowy_df.index[maska][0]
    obecny_stan = int(nowy_df.loc[indeks, "liczba"])

    if obecny_stan < n:
        raise ValueError(
            f"Za mało towaru '{nowy_df.loc[indeks, 'nazwa']}'. "
            f"Dostępne: {obecny_stan} szt., próba wydania: {n} szt."
        )

    # Przy stanie 0 towar zostaje w tabeli
    nowy_df.loc[indeks, "liczba"] = obecny_stan - int(n)
    return nowy_df


def niski_stan(df: pd.DataFrame, prog: int = 10) -> pd.DataFrame:
    """Dodatkowa funkcja: zwraca towary ze stanem mniejszym lub równym podanemu progowi."""
    return df.loc[df["liczba"] <= prog].copy()
