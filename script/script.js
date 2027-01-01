"use strict";

// Omtrent hvor stor del av timene hvert tema får
const vektIT1 = [
  { tema: "Programmering med JavaScript", prosent: 45, farge: "#ff7fab" },
  { tema: "Nettsider med HTML og CSS", prosent: 25, farge: "#ffd166" },
  { tema: "Database og publisering", prosent: 15, farge: "#6fdcf0" },
  { tema: "PC, nettverk og data", prosent: 10, farge: "#a78bfa" },
  { tema: "Drøfting og personvern", prosent: 5, farge: "#c5c9ef" }
];
const vektIT2 = [
  { tema: "Koding av spill", prosent: 45, farge: "#6fdcf0" },
  { tema: "Annen koding: Python, data og grafer", prosent: 40, farge: "#ffd166" },
  { tema: "Planlegge programmer og drøfte teknologi", prosent: 15, farge: "#c5c9ef" }
];

// Tegner stolpen og lista til ett fag
function visVekt(id, vekt) {
  const stolpe = document.querySelector(id + " .stolpe");
  const liste = document.querySelector(id + " ul");
  for (let i = 0; i < vekt.length; i++) {
    const del = document.createElement("div");
    del.style.width = vekt[i].prosent + "%";
    del.style.backgroundColor = vekt[i].farge;
    stolpe.appendChild(del);

    const linje = document.createElement("li");
    linje.className = "vektlinje";
    const prikk = document.createElement("span");
    prikk.className = "fargeprikk";
    prikk.style.backgroundColor = vekt[i].farge;
    const tema = document.createElement("span");
    tema.textContent = vekt[i].tema;
    const prosent = document.createElement("span");
    prosent.className = "prosent";
    prosent.textContent = vekt[i].prosent + " %";
    linje.appendChild(prikk);
    linje.appendChild(tema);
    linje.appendChild(prosent);
    liste.appendChild(linje);
  }
}

visVekt("#vektIT1", vektIT1);
visVekt("#vektIT2", vektIT2);
