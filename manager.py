import sys


class Manager:
    def __init__(self):
        self.stan_konta = 0.0
        self.magazyn = {}
        self.historia = []
        self.actions = {}
        self.plik_saldo = "saldo.txt"
        self.plik_magazyn = "magazyn.txt"
        self.plik_historia = "historia.txt"

        self.zaladuj_dane()

    def assign(self, name):
        def decorate(cb):
            self.actions[name] = cb

        return decorate

    def execute(self, name):
        if name not in self.actions:
            print("Nieznana komenda.")
        else:
            self.actions[name](self)

    def zaladuj_dane(self):
        """Wczytuje stan konta, magazyn i historie z plikow."""

        try:
            with open(self.plik_saldo) as fd:
                self.stan_konta = float(fd.read())
        except (FileNotFoundError, ValueError):
            self.stan_konta = 0.0

        # Magazyn
        self.magazyn = {}
        try:
            with open(self.plik_magazyn) as fd:
                linia_magazyn = fd.read()
                if linia_magazyn:
                    elementy = linia_magazyn.split(';')
                    for element in elementy:
                        try:
                            nazwa, ilosc_str, cena_str = element.split('|')
                            self.magazyn[nazwa] = {'ilosc': int(ilosc_str), 'cena': float(cena_str)}
                        except ValueError:
                            pass
        except FileNotFoundError:
            pass

        # Historia
        self.historia = []
        try:
            with open(self.plik_historia) as fd:
                self.historia = [line.strip() for line in fd.readlines()]
        except FileNotFoundError:
            pass

    def zapisz_dane(self):
        """Zapisuje stan konta, magazyn oraz cala historie."""
        try:
            with open(self.plik_saldo, "w") as fd:
                fd.write(str(self.stan_konta))
        except Exception:
            print("Blad zapisu salda.")

        linia_magazyn = ""
        for nazwa, dane in self.magazyn.items():
            linia_magazyn += f"{nazwa}|{dane['ilosc']}|{dane['cena']};"

        try:
            with open(self.plik_magazyn, "w") as fd:
                fd.write(linia_magazyn.rstrip(';'))
        except Exception:
            print("Blad zapisu magazynu.")

        try:
            linie_historii = [akcja + "\n" for akcja in self.historia]
            with open(self.plik_historia, "w") as fd:
                fd.writelines(linie_historii)
        except Exception:
            print("Blad zapisu historii.")

    def pobierz_kwote(self, komunikat):
        while True:
            wpis = input(komunikat)
            try:
                kwota = float(wpis)
                return kwota
            except ValueError:
                print("Błąd: Wprowadź poprawną wartość")

    def pobierz_liczbe_calkowita(self, komunikat):
        while True:
            wpis = input(komunikat)
            try:
                liczba = int(wpis)
                return liczba
            except ValueError:
                print("Błądwprowadź poprawną liczbę całkowitą")


# Inicjalizacja obiektu Managera (jedyna zmienna "globalna" w skrypcie)
manager = Manager()


# --- Definicje akcji przy użyciu dekoratora ---

@manager.assign("saldo")
def saldo_action(manager):
    kwota = manager.pobierz_kwote("Podaj kwotę do dodania lub odjęcia: ")
    if manager.stan_konta + kwota < 0:
        print("Saldo konta nie może być ujemne po tej operacji.")
    else:
        manager.stan_konta += kwota
        akcja = f"Saldo: Zmieniono o {kwota} PLN."
        manager.historia.append(akcja)
        print(f"Saldo: Zmiana zapisana. Aktualny stan: {manager.stan_konta} PLN.")


@manager.assign("sprzedaż")
def sprzedaz_action(manager):
    nazwa = input("Podaj nazwę sprzedawanego produktu: ")
    cena = manager.pobierz_kwote("Podaj cenę jednostkową (PLN): ")
    ilosc = manager.pobierz_liczbe_calkowita("Podaj liczbę sztuk: ")

    if cena <= 0 or ilosc <= 0:
        print("Błąd: Cena i liczba sztuk muszą być dodatnie.")
        return

    if nazwa not in manager.magazyn:
        print(f"Produkt '{nazwa}' nie jest dostępny w magazynie.")
    elif manager.magazyn[nazwa]['ilosc'] < ilosc:
        print(f" Zbyt mała ilość. Dostępnych jest tylko {manager.magazyn[nazwa]['ilosc']} sztuk.")
    else:
        manager.stan_konta += cena * ilosc
        manager.magazyn[nazwa]['ilosc'] -= ilosc

        if manager.magazyn[nazwa]['ilosc'] == 0:
            del manager.magazyn[nazwa]

        akcja = f"Sprzedaż: {ilosc}x {nazwa} po {cena} PLN. Zysk: {ilosc * cena} PLN."
        manager.historia.append(akcja)
        print("Sprzedaż zrealizowana. Konto zaktualizowane.")


@manager.assign("zakup")
def zakup_action(manager):
    nazwa = input("Podaj nazwę kupowanego produktu: ")
    cena = manager.pobierz_kwote("Podaj cenę jednostkową (PLN): ")
    ilosc = manager.pobierz_liczbe_calkowita("Podaj liczbę sztuk: ")
    koszt = cena * ilosc

    if cena <= 0 or ilosc <= 0:
        print("Błąd: Cena i liczba sztuk muszą być dodatni")
        return

    if manager.stan_konta - koszt < 0:
        print(f"Brak środków na koncie. Potrzebujesz {koszt} PLN, masz {manager.stan_konta} PLN.")
    else:
        manager.stan_konta -= koszt

        if nazwa in manager.magazyn:
            manager.magazyn[nazwa]['ilosc'] += ilosc
            manager.magazyn[nazwa]['cena'] = cena
        else:
            manager.magazyn[nazwa] = {'ilosc': ilosc, 'cena': cena}

        akcja = f"Zakup: {ilosc}x {nazwa} po {cena} PLN. Koszt: {koszt} PLN."
        manager.historia.append(akcja)
        print("Zakup udany. Konto i magazyn zaktualizowane.")


@manager.assign("konto")
def konto_action(manager):
    print(f"Aktualny stan konta: {manager.stan_konta} PLN.")


@manager.assign("lista")
def lista_action(manager):
    print("Stan magazynu")
    if manager.magazyn:
        for nazwa, dane in manager.magazyn.items():
            print(f"Produkt: {nazwa}, Ilość: {dane['ilosc']} szt., Cena: {dane['cena']} PLN")
    else:
        print("Magazyn jest pusty.")


@manager.assign("magazyn")
def magazyn_action(manager):
    nazwa = input("Podaj nazwę produktu, który chcesz sprawdzić: ")

    if nazwa in manager.magazyn:
        dane = manager.magazyn[nazwa]
        print(f"Stan dla {nazwa}:")
        print(f"Ilość: {dane['ilosc']} szt.")
        print(f"Cena jednostkowa: {dane['cena']} PLN")
    else:
        print(f"Produkt '{nazwa}' nie został znaleziony w magazynie.")


@manager.assign("przegląd")
def przeglad_action(manager):
    print(f"Zapisanych jest {len(manager.historia)} akcji (indeksy: 0 do {len(manager.historia) - 1}).")

    if not manager.historia:
        print("Historia operacji jest pusta.")
        return

    start_str = input("Podaj indeks początkowy 'od' (lub zostaw puste dla 0): ")
    stop_str = input("Podaj indeks końcowy 'do' (lub zostaw puste dla końca): ")

    if start_str == "":
        start_index = 0
    else:
        start_index = int(start_str)

    if stop_str == "":
        stop_index = len(manager.historia)
    else:
        stop_index = int(stop_str) + 1

    if start_index < 0 or stop_index > len(manager.historia) + 1 or start_index >= stop_index:
        print("Błąd : Wprowadzony zakres jest niepoprawny")
        return

    print("Historia operacji")
    for index, akcja in enumerate(manager.historia):
        if index >= start_index and index < stop_index:
            print(f"[{index}]: {akcja}")


@manager.assign("koniec")
def koniec_action(manager):
    manager.zapisz_dane()
    print("Do zobaczenia")


print("Witaj w systemie zarządzania firmą.")

while True:
    print(" Dostępne komendy")
    print("saldo, sprzedaż, zakup, konto, lista, magazyn, przegląd, koniec")
    komenda = input("Wprowadź komendę: ").lower()

    if komenda == "koniec":
        manager.execute("koniec")
        break

    manager.execute(komenda)