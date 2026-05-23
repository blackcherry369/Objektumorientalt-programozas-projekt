from abc import ABC, abstractmethod
from datetime import datetime

# 1. Járat absztrakt alaposztály
class Jarat(ABC):
    def __init__(self, jaratszam: str, celallomas: str, jegyar: int):
        self.__jaratszam = jaratszam        # Non-public (privát) attribútum
        self.__celallomas = celallomas      # Non-public (privát) attribútum
        self.__jegyar = jegyar              # Non-public (privát) attribútum

    # Getterek a privát attribútumok eléréséhez
    @property
    def jaratszam(self):
        return self.__jaratszam

    @property
    def celallomas(self):
        return self.__celallomas

    @property
    def jegyar(self):
        return self.__jegyar

    @abstractmethod
    def info_megjelenites(self) -> str:
        pass


# 2. Belföldi Járat osztály (Öröklődés)
class BelfoldiJarat(Jarat):
    def __init__(self, jaratszam: str, celallomas: str, jegyar: int, terminal: str):
        super().__init__(jaratszam, celallomas, jegyar)
        self.__terminal = terminal

    def info_megjelenites(self) -> str:
        return f"Belföldi Járat [{self.jaratszam}] -> Célállomás: {self.celallomas}, Ár: {self.jegyar} Ft (Terminál: {self.__terminal})"


# 3. Nemzetközi Járat osztály (Öröklődés)
class NemzetkoziJarat(Jarat):
    def __init__(self, jaratszam: str, celallomas: str, jegyar: int, szukseges_utlevel: bool):
        super().__init__(jaratszam, celallomas, jegyar)
        self.__szukseges_utlevel = szukseges_utlevel

    def info_megjelenites(self) -> str:
        utlevel_info = "Útlevél szükséges" if self.__szukseges_utlevel else "Személyi elég"
        return f"Nemzetközi Járat [{self.jaratszam}] -> Célállomás: {self.celallomas}, Ár: {self.jegyar} Ft ({utlevel_info})"


# 4. Légitársaság osztály
class Legitarsasag:
    def __init__(self, nev: str):
        self.__nev = nev
        self.__jaratok = []

    @property
    def nev(self):
        return self.__nev

    def jarat_hozzaadas(self, jarat: Jarat):
        self.__jaratok.append(jarat)

    def jarat_keres(self, jaratszam: str) -> Jarat:
        for jarat in self.__jaratok:
            if jarat.jaratszam == jaratszam:
                return jarat
        return None

    def jaratok_listazasa(self):
        if not self.__jaratok:
            print("Nincsenek elérhető járatok.")
        for jarat in self.__jaratok:
            print(jarat.info_megjelenites())


# 5. JegyFoglalás osztály
class JegyFoglalastKezelo:
    def __init__(self, legitarsasag: Legitarsasag):
        self.__legitarsasag = legitarsasag
        self.__foglalasok = {}  # Szótár a foglalásoknak: {foglalas_id: (jarat, datum)}
        self.__id_szamlalo = 1001

    def foglalas_letrehozasa(self, jaratszam: str, datum_str: str):
        # Hibakezelés és Adatvalidáció
        try:
            foglalas_datum = datetime.strptime(datum_str, "%Y-%m-%d")
        except ValueError:
            print("Hiba: Érvénytelen dátum formátum! Kérjük YYYY-MM-DD formátumot használj.")
            return

        # Validáció: A foglalás időpontja a jövőben van-e
        if foglalas_datum < datetime.now():
            print("Hiba: Nem foglalhatsz jegyet múltbéli időpontra!")
            return

        # Validáció: Létezik-e a járat
        jarat = self.__legitarsasag.jarat_keres(jaratszam)
        if not jarat:
            print(f"Hiba: A '{jaratszam}' számú járat nem található!")
            return

        # Foglalás rögzítése
        foglalas_id = str(self.__id_szamlalo)
        self.__foglalasok[foglalas_id] = (jarat, foglalas_datum)
        self.__id_szamlalo += 1

        print(f"Sikeres foglalás! Azonosító: {foglalas_id} | Ár: {jarat.jegyar} Ft")
        return foglalas_id

    def foglalas_lemondasa(self, foglalas_id: str):
        # Hibakezelés és Validáció lemondáskor
        if foglalas_id in self.__foglalasok:
            del self.__foglalasok[foglalas_id]
            print(f"A(z) {foglalas_id} számú foglalást sikeresen töröltük.")
        else:
            print(f"Hiba: Nem található foglalás ezzel az azonosítóval: {foglalas_id}")

    def foglalasok_listazasa(self):
        if not self.__foglalasok:
            print("Jelenleg nincsenek aktív foglalások.")
            return

        print("\n--- Aktív Foglalások Listája ---")
        for fid, (jarat, datum) in self.__foglalasok.items():
            print(f"Foglalás ID: {fid} | Járat: {jarat.jaratszam} ({jarat.celallomas}) | Dátum: {datum.strftime('%Y-%m-%d')}")


# --- Rendszer inicializálása adatokkal ---
def rendszer_feltoltes():
    gde_air = Legitarsasag("GDE Airways")
    
    # 1 db belföldi és 2 db nemzetközi járat létrehozása
    gde_air.jarat_hozzaadas(BelfoldiJarat("B101", "Debrecen", 15000, "Terminal A"))
    gde_air.jarat_hozzaadas(NemzetkoziJarat("N202", "London", 45000, True))
    gde_air.jarat_hozzaadas(NemzetkoziJarat("N303", "Róma", 38000, False))
    
    kezelo = JegyFoglalastKezelo(gde_air)
    
    # Rendszer feltöltése 6 db alapértelmezett foglalással
    kezelo.foglalas_letrehozasa("B101", "2026-07-15")
    kezelo.foglalas_letrehozasa("B101", "2026-08-20")
    kezelo.foglalas_letrehozasa("N202", "2026-06-10")
    kezelo.foglalas_letrehozasa("N202", "2026-09-12")
    kezelo.foglalas_letrehozasa("N303", "2026-07-01")
    kezelo.foglalas_letrehozasa("N303", "2026-10-05")
    
    return gde_air, kezelo


# --- Felhasználói Interfész (Konzolos Menü) ---
def main():
    legitarsasag, kezelo = rendszer_feltoltes()
    
    while True:
        print(f"\n===== {legitarsasag.nev} Jegyfoglalási Rendszer =====")
        print("1. Elérhető járatok listázása")
        print("2. Jegy foglalása")
        print("3. Foglalás lemondása")
        print("4. Foglalások listázása")
        print("0. Kilépés")
        
        valasztas = input("Válassz egy menüpontot: ").strip()
        
        if valasztas == "1":
            print("\n--- Elérhető Járatok ---")
            legitarsasag.jaratok_listazasa()
            
        elif valasztas == "2":
            print("\n--- Új foglalás indítása ---")
            jaratszam = input("Add meg a járat számát (pl. B101): ").strip().upper()
            datum = input("Add meg az utazás dátumát (ÉÉÉÉ-HH-NN): ").strip()
            kezelo.foglalas_letrehozasa(jaratszam, datum)
            
        elif valasztas == "3":
            print("\n--- Foglalás lemondása ---")
            fid = input("Add meg a törölni kívánt foglalás ID-ját: ").strip()
            kezelo.foglalas_lemondasa(fid)
            
        elif valasztas == "4":
            kezelo.foglalasok_listazasa()
            
        elif valasztas == "0":
            print("Köszönjük, hogy a mi rendszerünket használta! Kilépés...")
            break
        else:
            print("Érvénytelen menüpont! Kérjük válassz a megadott lehetőségek közül.")

if __name__ == "__main__":
    main()