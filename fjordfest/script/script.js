"use strict";

// Artistene. I faget hentes slike data fra en database på nett
const artister = [
  { navn: "Nattbuss", dag: "Fredag", sjanger: "Elektronika", pris: 290, bilde: "nattbuss_lydboelger.svg", antall: 0 },
  { navn: "Måkene", dag: "Lørdag", sjanger: "Indie", pris: 240, bilde: "maakene_lydboelger.svg", antall: 0 },
  { navn: "Lys i mars", dag: "Fredag", sjanger: "Pop", pris: 350, bilde: "lys_i_mars_lydboelger.svg", antall: 0 },
  { navn: "Betong", dag: "Lørdag", sjanger: "Rap", pris: 320, bilde: "betong_lydboelger.svg", antall: 0 },
  { navn: "Bølgelengde", dag: "Lørdag", sjanger: "Synth", pris: 210, bilde: "boelgelengde_lydboelger.svg", antall: 0 },
  { navn: "Tante Torden", dag: "Fredag", sjanger: "Rock", pris: 270, bilde: "tante_torden_lydboelger.svg", antall: 0 }
];
const maksAntall = 8;

// Elementene vi trenger fra HTML-en
const artistliste = document.querySelector("#artistliste");
const kurvliste = document.querySelector("#kurvliste");
const filterknapper = document.querySelectorAll(".filter");
const sortering = document.querySelector("#sortering");
const melding = document.querySelector("#melding");
const temaKnapp = document.querySelector("#temaKnapp");

let valgtDag = "Alle";

// Lager et element med tekst og klasse
function lagElement(type, tekst, klasse) {
  const element = document.createElement(type);
  element.textContent = tekst;
  if (klasse) {
    element.className = klasse;
  }
  return element;
}

// Lager en knapp som kjører en funksjon når den trykkes på
function lagKnapp(tekst, beskrivelse, funksjon) {
  const knapp = lagElement("button", tekst);
  knapp.setAttribute("aria-label", beskrivelse);
  knapp.addEventListener("click", funksjon);
  return knapp;
}

// Sammenligner to artister ut fra valget i nedtrekkslista
function sammenlign(a, b) {
  if (sortering.value === "navnStigende") {
    return a.navn.localeCompare(b.navn, "no");
  } else if (sortering.value === "navnSynkende") {
    return b.navn.localeCompare(a.navn, "no");
  } else if (sortering.value === "prisStigende") {
    return a.pris - b.pris;
  }
  return b.pris - a.pris;
}

// Lager kortet til én artist
function lagArtistkort(artist) {
  const kort = lagElement("article", "", "artist");
  const bilde = document.createElement("img");
  bilde.src = "src/" + artist.bilde;
  bilde.alt = "Fargerike lydbølger for " + artist.navn;

  const info = lagElement("div", "", "artistInfo");
  info.appendChild(lagElement("h3", artist.navn));
  info.appendChild(lagElement("p", artist.pris + " kr", "pris"));
  info.appendChild(lagElement("p", artist.sjanger + ", " + artist.dag.toLowerCase(), "sjanger"));
  info.appendChild(lagKnapp("Legg i kurv", "Legg " + artist.navn + " i kurven", function () {
    endreAntall(artist, 1);
  }));

  kort.appendChild(bilde);
  kort.appendChild(info);
  return kort;
}

// Viser artistene som passer med valgt dag, i valgt rekkefølge
function visArtister() {
  artistliste.innerHTML = "";
  artister.sort(sammenlign);
  for (let i = 0; i < artister.length; i++) {
    if (valgtDag === "Alle" || artister[i].dag === valgtDag) {
      artistliste.appendChild(lagArtistkort(artister[i]));
    }
  }
}

// Endrer antall billetter, lagrer og oppdaterer kurven
function endreAntall(artist, endring) {
  const nyttAntall = artist.antall + endring;
  if (nyttAntall > maksAntall) {
    visMelding("Du kan kjøpe høyst " + maksAntall + " billetter til hver konsert.", true);
    return;
  }
  artist.antall = nyttAntall;
  localStorage.setItem("fjordfest_" + artist.navn, artist.antall);
  visMelding("", false);
  visKurv();
}

// Lager én linje i kurven
function lagKurvlinje(artist) {
  const linje = document.createElement("li");
  linje.appendChild(lagElement("span", artist.navn, "kurvnavn"));
  linje.appendChild(lagKnapp("-", "Én færre til " + artist.navn, function () {
    endreAntall(artist, -1);
  }));
  linje.appendChild(lagElement("span", artist.antall));
  linje.appendChild(lagKnapp("+", "Én til for " + artist.navn, function () {
    endreAntall(artist, 1);
  }));
  linje.appendChild(lagKnapp("Slett", "Fjern " + artist.navn + " fra kurven", function () {
    endreAntall(artist, -artist.antall);
  }));
  return linje;
}

// Regner ut hvor mange billetter som ligger i kurven
function finnAntallBilletter() {
  let antall = 0;
  for (let i = 0; i < artister.length; i++) {
    antall += artister[i].antall;
  }
  return antall;
}

// Viser kurven og totalprisen
function visKurv() {
  let total = 0;
  kurvliste.innerHTML = "";
  for (let i = 0; i < artister.length; i++) {
    if (artister[i].antall > 0) {
      kurvliste.appendChild(lagKurvlinje(artister[i]));
      total += artister[i].antall * artister[i].pris;
    }
  }
  const antall = finnAntallBilletter();
  document.querySelector("#antallIKurv").textContent = antall;
  document.querySelector("#total").textContent = antall === 0 ? "Kurven er tom." : "Totalt: " + total + " kr";
}

// Viser en melding på siden. Feil får egen farge
function visMelding(tekst, erFeil) {
  melding.textContent = tekst;
  melding.classList.toggle("feil", erFeil);
}

// Sjekker bestillingen før den godtas
function bestill(hendelse) {
  hendelse.preventDefault();
  const kallenavn = document.querySelector("#kallenavn").value.trim();
  const antall = finnAntallBilletter();
  if (antall === 0) {
    visMelding("Legg minst én billett i kurven først.", true);
  } else if (kallenavn === "") {
    visMelding("Skriv et kallenavn på bestillingen.", true);
  } else {
    for (let i = 0; i < artister.length; i++) {
      endreAntall(artister[i], -artister[i].antall);
    }
    visMelding("Takk, " + kallenavn + "! Du har bestilt " + antall + " billetter. (Bare på liksom.)", false);
  }
}

// Bytter mellom lyst og mørkt tema
function byttTema() {
  const erDag = document.body.classList.toggle("dag");
  temaKnapp.textContent = erDag ? "Natt" : "Dag";
}

// Henter kurven fra forrige besøk
for (let i = 0; i < artister.length; i++) {
  artister[i].antall = Number(localStorage.getItem("fjordfest_" + artister[i].navn));
}

// Lyttere
for (let i = 0; i < filterknapper.length; i++) {
  filterknapper[i].addEventListener("click", function () {
    document.querySelector(".valgt").classList.remove("valgt");
    filterknapper[i].classList.add("valgt");
    valgtDag = filterknapper[i].dataset.dag;
    visArtister();
  });
}
sortering.addEventListener("change", visArtister);
temaKnapp.addEventListener("click", byttTema);
document.querySelector("#bestilling").addEventListener("submit", bestill);

visArtister();
visKurv();
