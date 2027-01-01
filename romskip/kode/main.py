"""Romskip: samle stjerner og styr unna asteroidene."""
import asyncio
import math
import random

import pygame as pg


class Romting:
    """Superklasse for alt som beveger seg i spillet."""

    def __init__(self, vindu: pg.Surface, x: int, y: int, storrelse: int, fart: int):
        self.vindu = vindu
        self.rect = pg.Rect(0, 0, storrelse, storrelse)
        self.rect.center = (x, y)
        self.fart = fart

    def flytt(self) -> None:
        """Flytter tingen nedover."""
        self.rect.y += self.fart

    def er_ute(self) -> bool:
        """Sjekker om tingen har forlatt vinduet."""
        return self.rect.top > self.vindu.get_height()

    def tegn(self) -> None:
        """Hver subklasse tegner seg selv."""
        pg.draw.rect(self.vindu, "white", self.rect)


class Stjerne(Romting):
    """En stjerne som gir poeng."""

    def __init__(self, vindu: pg.Surface, x: int, fart: int):
        super().__init__(vindu, x, -30, 34, fart)
        self.poeng = 10

    def tegn(self) -> None:
        punkter = []
        for i in range(10):
            # Annethvert punkt ligger langt ut og langt inn
            radius = self.rect.width / 2 if i % 2 == 0 else self.rect.width / 4.5
            vinkel = math.radians(i * 36 - 90)
            punkter.append((self.rect.centerx + radius * math.cos(vinkel),
                            self.rect.centery + radius * math.sin(vinkel)))
        pg.draw.polygon(self.vindu, "#ffd166", punkter)


class Asteroide(Romting):
    """En stein som tar et liv når den treffer romskipet."""

    def __init__(self, vindu: pg.Surface, x: int, storrelse: int, fart: int):
        super().__init__(vindu, x, -storrelse, storrelse, fart)
        self.vinkel = 0
        self.spinn = random.choice([-2, -1, 1, 2])
        # Ujevn kant, så ingen asteroider er like
        self.kant = [random.uniform(0.8, 1.1) for _ in range(11)]

    def flytt(self) -> None:
        super().flytt()
        self.vinkel += self.spinn

    def tegn(self) -> None:
        radius = self.rect.width / 2
        punkter = []
        for i in range(len(self.kant)):
            vinkel = math.radians(self.vinkel + i * 360 / len(self.kant))
            punkter.append((self.rect.centerx + radius * self.kant[i] * math.cos(vinkel),
                            self.rect.centery + radius * self.kant[i] * math.sin(vinkel)))
        pg.draw.polygon(self.vindu, "#7d7a94", punkter)
        pg.draw.polygon(self.vindu, "#b6b3cc", punkter, 3)
        pg.draw.circle(self.vindu, "#5f5c75", self.rect.center, radius * 0.25)


class Romskip(Romting):
    """Romskipet som spilleren styrer."""

    def __init__(self, vindu: pg.Surface):
        super().__init__(vindu, vindu.get_width() // 2, vindu.get_height() - 80, 46, 8)
        self.liv = 3
        self.trygg_tid = 0

    def styr(self) -> None:
        """Styrer med piltaster, A og D, eller med mus og finger."""
        taster = pg.key.get_pressed()
        retning = 0
        if taster[pg.K_LEFT] or taster[pg.K_a]:
            retning = -1
        elif taster[pg.K_RIGHT] or taster[pg.K_d]:
            retning = 1
        elif pg.mouse.get_pressed()[0]:
            avstand = pg.mouse.get_pos()[0] - self.rect.centerx
            if abs(avstand) > self.fart:
                retning = 1 if avstand > 0 else -1
        self.rect.x += retning * self.fart
        self.rect.clamp_ip(self.vindu.get_rect())
        if self.trygg_tid > 0:
            self.trygg_tid -= 1

    def ta_skade(self) -> None:
        """Mister et liv, og er trygg i ett sekund etterpå."""
        if self.trygg_tid == 0:
            self.liv -= 1
            self.trygg_tid = 60

    def tegn(self) -> None:
        # Skipet blinker når det nettopp er truffet
        if self.trygg_tid % 10 >= 5:
            return
        r = self.rect
        flamme = random.randint(12, 26)
        pg.draw.polygon(self.vindu, "#ff7e3d", [(r.centerx - 9, r.bottom - 6), (r.centerx + 9, r.bottom - 6),
                                                (r.centerx, r.bottom + flamme)])
        pg.draw.polygon(self.vindu, "#ff6b9d", [(r.left, r.bottom), (r.centerx, r.top + 16), (r.right, r.bottom)])
        pg.draw.polygon(self.vindu, "#f5f3ff", [(r.centerx - 13, r.bottom - 4), (r.centerx, r.top - 8),
                                                (r.centerx + 13, r.bottom - 4)])
        pg.draw.circle(self.vindu, "#5de0e6", (r.centerx, r.centery + 2), 6)


class Spill:
    """Styrer vinduet, spill-løkka, poeng og vanskelighetsgrad."""

    def __init__(self):
        pg.init()
        self.bredde = 960
        self.hoyde = 540
        self.fps = 60
        self.bakgrunn = "#0b1030"
        self.vindu = pg.display.set_mode((self.bredde, self.hoyde))
        pg.display.set_caption("Romskip")
        self.klokke = pg.time.Clock()
        self.stor_font = pg.font.Font(None, 84)
        self.font = pg.font.Font(None, 36)
        self.himmel = [[random.randrange(self.bredde), random.randrange(self.hoyde), random.randint(1, 3)]
                       for _ in range(90)]
        self.rekord = 0
        self.er_i_gang = False
        self.start_runde()

    def start_runde(self) -> None:
        """Nullstiller alt før en ny runde."""
        self.skip = Romskip(self.vindu)
        self.stjerner: list[Stjerne] = []
        self.asteroider: list[Asteroide] = []
        self.poeng = 0
        self.tid = 0

    def nivaa(self) -> int:
        """Spillet blir vanskeligere for hvert 100. poeng."""
        return 1 + self.poeng // 100

    def lag_romting(self) -> None:
        """Lager nye stjerner og asteroider med jevne mellomrom."""
        self.tid += 1
        if self.tid % 45 == 0:
            self.stjerner.append(Stjerne(self.vindu, random.randint(30, self.bredde - 30), 4))
        mellomrom = max(14, 44 - 5 * self.nivaa())
        if self.tid % mellomrom == 0:
            x = random.randint(30, self.bredde - 30)
            fart = random.randint(3, 4 + min(self.nivaa(), 6))
            self.asteroider.append(Asteroide(self.vindu, x, random.randint(34, 74), fart))

    def oppdater(self) -> None:
        """Flytter alt og sjekker kollisjoner."""
        self.skip.styr()
        self.lag_romting()
        for ting in self.stjerner + self.asteroider:
            ting.flytt()

        for stjerne in self.stjerner:
            if stjerne.rect.colliderect(self.skip.rect):
                self.poeng += stjerne.poeng
        for asteroide in self.asteroider:
            # Litt mindre treffområde, så spillet føles rettferdig
            if asteroide.rect.inflate(-14, -14).colliderect(self.skip.rect.inflate(-14, -8)):
                self.skip.ta_skade()

        # Behold bare det som fortsatt er med i spillet
        self.stjerner = [s for s in self.stjerner if not s.er_ute() and not s.rect.colliderect(self.skip.rect)]
        self.asteroider = [a for a in self.asteroider if not a.er_ute()]

        if self.skip.liv == 0:
            self.rekord = max(self.rekord, self.poeng)
            self.er_i_gang = False

    def skriv(self, tekst: str, font: pg.font.Font, farge: str, y: int) -> None:
        """Skriver tekst midt i vinduet."""
        bilde = font.render(tekst, True, farge)
        self.vindu.blit(bilde, bilde.get_rect(center=(self.bredde // 2, y)))

    def tegn_himmel(self) -> None:
        """Tegner stjernehimmelen. Store prikker flytter seg raskest."""
        self.vindu.fill(self.bakgrunn)
        for prikk in self.himmel:
            prikk[1] = (prikk[1] + prikk[2]) % self.hoyde
            pg.draw.circle(self.vindu, "#8f95d6", prikk[:2], prikk[2])

    def tegn(self) -> None:
        """Tegner hele bildet på nytt."""
        self.tegn_himmel()
        for ting in self.stjerner + self.asteroider:
            ting.tegn()
        if self.er_i_gang:
            self.skip.tegn()
            status = f"Poeng: {self.poeng}    Liv: {self.skip.liv}    Nivå: {self.nivaa()}"
            self.vindu.blit(self.font.render(status, True, "white"), (20, 18))
        else:
            self.tegn_meny()
        pg.display.flip()

    def tegn_meny(self) -> None:
        """Viser startbildet, eller resultatet etter en runde."""
        if self.tid == 0:
            self.skriv("ROMSKIP", self.stor_font, "#ffd166", 180)
            self.skriv("Samle stjerner. Unngå asteroidene.", self.font, "white", 260)
        else:
            self.skriv(f"{self.poeng} poeng", self.stor_font, "#ffd166", 180)
            self.skriv(f"Rekord: {self.rekord}", self.font, "white", 260)
        self.skriv("Styr med piltastene, eller hold inne der du vil fly", self.font, "#b9bce6", 320)
        self.skriv("Trykk mellomrom eller på skjermen for å starte", self.font, "#ff6b9d", 380)

    def sjekk_hendelser(self) -> bool:
        """Leser hendelser. Returnerer False når spillet skal avsluttes."""
        for hendelse in pg.event.get():
            if hendelse.type == pg.QUIT:
                return False
            vil_starte = hendelse.type == pg.MOUSEBUTTONDOWN or (
                hendelse.type == pg.KEYDOWN and hendelse.key == pg.K_SPACE)
            if vil_starte and not self.er_i_gang:
                self.start_runde()
                self.er_i_gang = True
        return True

    async def kjor(self) -> None:
        """Spill-løkka."""
        fortsett = True
        while fortsett:
            fortsett = self.sjekk_hendelser()
            if self.er_i_gang:
                self.oppdater()
            self.tegn()
            self.klokke.tick(self.fps)
            # Trengs bare for at spillet skal virke i nettleseren
            await asyncio.sleep(0)
        pg.quit()


if __name__ == "__main__":
    asyncio.run(Spill().kjor())
