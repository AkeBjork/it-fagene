"""Leser tall fra SSB og viser hvor mye ulike aldersgrupper spiller."""
import csv
from pathlib import Path

import matplotlib.pyplot as plt

SRC = Path(__file__).resolve().parent / "src"
MANGLER = ".."  # SSB skriver to punktum når et tall mangler


class Aldersgruppe:
    """En aldersgruppe med minutter spilt per dag, ett tall per år."""

    def __init__(self, navn: str, minutter: list[float]):
        self.navn = navn
        self.minutter = minutter

    def endring(self) -> int:
        """Forskjellen mellom siste og første år."""
        return int(self.minutter[-1] - self.minutter[0])


def til_tall(tekst: str) -> float:
    """Gjør om tekst til tall. Manglende tall blir nan, som gir hull i grafen."""
    if tekst == MANGLER:
        return float("nan")
    return float(tekst)


def les_fil(fil: Path) -> tuple[list[int], list[Aldersgruppe]]:
    """Returnerer årene og alle aldersgruppene i fila."""
    grupper = []
    with open(fil, encoding="utf-8") as f:
        leser = csv.reader(f, delimiter=";")
        overskrift = next(leser)
        aar = [int(tekst) for tekst in overskrift[1:]]
        for rad in leser:
            minutter = [til_tall(tekst) for tekst in rad[1:]]
            grupper.append(Aldersgruppe(rad[0], minutter))
    return aar, grupper


def skriv_endringer(aar: list[int], grupper: list[Aldersgruppe]) -> None:
    """Skriver ut en tabell, og gruppen som har økt mest."""
    print(f"{'Alder':<12}{aar[0]:>6}{aar[-1]:>6}{'Endring':>10}")
    for gruppe in grupper:
        print(f"{gruppe.navn:<12}{gruppe.minutter[0]:>6.0f}{gruppe.minutter[-1]:>6.0f}{gruppe.endring():>+10}")

    mest = grupper[0]
    for gruppe in grupper:
        if gruppe.endring() > mest.endring():
            mest = gruppe
    print(f"\nStørst økning: {mest.navn}, {mest.endring()} minutter mer per dag")


def tegn_graf(aar: list[int], grupper: list[Aldersgruppe]) -> None:
    """Tegner én linje per aldersgruppe og lagrer grafen som bilde."""
    plt.figure(figsize=(10, 5.6))
    for gruppe in grupper:
        plt.plot(aar, gruppe.minutter, marker="o", linewidth=2.5, label=gruppe.navn)
    plt.title("Hvor mye spiller vi? Digitale spill en gjennomsnittsdag")
    plt.xlabel("År")
    plt.ylabel("Minutter per dag")
    plt.xticks(aar)
    plt.ylim(0, 105)
    plt.grid(alpha=0.3)
    plt.legend(title="Alder", loc="upper center", ncol=5)
    plt.figtext(0.99, 0.01, "Kilde: SSB, tabell 12947. Tall for 2022 mangler.", ha="right", fontsize=9)
    plt.tight_layout(rect=(0, 0.03, 1, 1))
    plt.savefig(SRC.parent / "spilltid_graf.png", dpi=160)
    plt.show()


def main() -> None:
    """Kjører hele programmet."""
    try:
        aar, grupper = les_fil(SRC / "spilltid_ssb.csv")
    except FileNotFoundError:
        print("Fant ikke spilltid_ssb.csv. Den skal ligge i mappen src.")
        return
    skriv_endringer(aar, grupper)
    tegn_graf(aar, grupper)


if __name__ == "__main__":
    main()
