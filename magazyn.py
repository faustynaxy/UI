import random
import pandas as pd

KOLUMNY = ["nazwa", "liczba"]

# Przykładowy wariant: magazyn e-commerce / kompletacji zamówień
DOMYSLNE_TOWARY = (
    "Karton 40x30x20",
    "Folia bąbelkowa rolka",
    "Taśma pakowa przeźroczysta",
    "Etykieta kurierska A6",
    "Wypełniacz skropak",
    "Koperta bąbelkowa C5",
    "Narożniki ochronne",
)


def _normalizuj_nazwe(nazwa: str) -> str:
    """Czyści nazwę towaru i waliduje, czy nie jest pusta."""
    oczekiwana = nazwa.strip()
    if not oczekiwana:
        raise ValueError("Nazwa towaru nie może być pusta.")
    return oczekiwana


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Tworzy powtarzalny DataFrame z początkowym stanem magazynowym."""
    generator = random.Random(seed)
    wiersze = [
        {"nazwa": towar, "liczba": generator.randint(0, 30)}
        for towar in DOMYSLNE_TOWARY
    ]
    ramka = pd.DataFrame(wiersze, columns=KOLUMNY)
    ramka["liczba"] = ramka["liczba"].astype("int64")
    return ramka


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Przyjmuje towar na stan (zwiększa istniejący lub dopisuje nowy wiersz)."""
    nazwa_czysta = _normalizuj_nazwe(nazwa)
    ilosc = int(n)
    if ilosc < 1:
        raise ValueError("Ilość przyjęcia musi wynosić co najmniej 1.")

    kopia = df.copy()
    klucz = nazwa_czysta.casefold()
    dopasowania = kopia.index[kopia["nazwa"].str.casefold() == klucz].tolist()

    if dopasowania:
        idx = dopasowania[0]
        obecna = int(kopia.at[idx, "liczba"])
        kopia.loc[idx, "liczba"] = obecna + ilosc
        return kopia

    nowy = pd.DataFrame([{"nazwa": nazwa_czysta, "liczba": ilosc}], columns=KOLUMNY)
    return pd.concat([kopia, nowy], ignore_index=True)


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Wydaje towar z magazynu. Zgłasza ValueError przy braku lub niedoborze."""
    nazwa_czysta = _normalizuj_nazwe(nazwa)
    ilosc = int(n)
    if ilosc < 1:
        raise ValueError("Ilość wydania musi wynosić co najmniej 1.")

    kopia = df.copy()
    klucz = nazwa_czysta.casefold()
    dopasowania = kopia.index[kopia["nazwa"].str.casefold() == klucz].tolist()

    if not dopasowania:
        raise ValueError(f"Nie znaleziono towaru: '{nazwa_czysta}'.")

    idx = dopasowania[0]
    stan_przed = int(kopia.at[idx, "liczba"])

    if stan_przed < ilosc:
        raise ValueError(
            f"Niewystarczający stan dla '{kopia.at[idx, 'nazwa']}' "
            f"(dostępne: {stan_przed}, wymagane: {ilosc})."
        )

    kopia.loc[idx, "liczba"] = stan_przed - ilosc
    return kopia


def suma_i_zerowe(df: pd.DataFrame) -> tuple[int, int]:
    """Dodatkowa funkcja: zwraca (łączną liczbę sztuk, liczbę pozycji ze stanem 0)."""
    if df.empty:
        return 0, 0
    lacznie = int(df["liczba"].sum())
    zerowe = int((df["liczba"] == 0).sum())
    return lacznie, zerowe
