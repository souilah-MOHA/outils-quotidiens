"""Cree un planning de revision et l'exporte pour Google Agenda ou Outlook.

Plus le coefficient d'une matiere est grand, plus elle revient souvent.
    python planning.py 2027-05-10 Maths:4 Physique:3 Anglais:2 --debut 2027-04-01
"""
import argparse
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path


def lire_matiere(texte):
    """Transforme "Maths:4" en ("Maths", 4)."""
    nom, _, coef = texte.rpartition(":")
    if not nom.strip() or not coef.isdigit() or int(coef) == 0:
        raise argparse.ArgumentTypeError(f"ecris Matiere:coefficient, pas {texte!r}")
    return nom.strip(), int(coef)


def repartir(matieres, nombre):
    """Choisit une matiere par seance selon les coefficients.

    A chaque seance, chaque matiere gagne des points egaux a son coefficient.
    Celle qui a le plus de points est choisie, puis elle perd le total.
    """
    total = sum(matieres.values())
    points = dict.fromkeys(matieres, 0)
    resultat = []
    for _ in range(nombre):
        for nom, coef in matieres.items():
            points[nom] += coef
        choisie = max(points, key=points.get)
        points[choisie] -= total
        resultat.append(choisie)
    return resultat


def creer(matieres, debut, examen, par_jour=2, heure=18):
    """Liste les seances (date et heure, matiere), de debut a la veille."""
    jours = (examen - debut).days
    noms = iter(repartir(matieres, jours * par_jour))
    return [
        (datetime.combine(debut + timedelta(days=j), time(heure + s)), next(noms))
        for j in range(jours)
        for s in range(par_jour)
    ]


def en_ics(seances):
    """Convertit les seances (50 min chacune) au format calendrier .ics."""
    echappe = str.maketrans({"\\": "\\\\", ",": "\\,", ";": "\\;"})
    maintenant = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lignes = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//outils-quotidiens//FR"]
    for debut, nom in seances:
        fin = debut + timedelta(minutes=50)
        lignes += [
            "BEGIN:VEVENT",
            f"UID:{debut:%Y%m%dT%H%M}@outils-quotidiens",
            f"DTSTAMP:{maintenant}",
            f"DTSTART:{debut:%Y%m%dT%H%M%S}",
            f"DTEND:{fin:%Y%m%dT%H%M%S}",
            f"SUMMARY:Revision {nom.translate(echappe)}",
            "END:VEVENT",
        ]
    return "\r\n".join(lignes + ["END:VCALENDAR", ""])


def main():
    p = argparse.ArgumentParser(description="Cree un planning de revision.")
    p.add_argument("examen", type=date.fromisoformat, help="date AAAA-MM-JJ")
    p.add_argument("matieres", nargs="+", type=lire_matiere, help="ex. Maths:4")
    p.add_argument("--debut", type=date.fromisoformat, default=date.today())
    p.add_argument("--par-jour", type=int, default=2, help="seances par jour")
    p.add_argument("--heure", type=int, default=18, help="heure de la 1re seance")
    p.add_argument("--sortie", type=Path, default=Path("planning.ics"))
    a = p.parse_args()
    if a.examen <= a.debut:
        p.error("l'examen doit etre apres le debut")
    if a.par_jour < 1 or a.heure < 0 or a.heure + a.par_jour > 24:
        p.error("les seances doivent tenir dans la journee")

    matieres = dict(a.matieres)
    seances = creer(matieres, a.debut, a.examen, a.par_jour, a.heure)
    a.sortie.write_text(en_ics(seances), encoding="utf-8", newline="")
    for nom in matieres:
        print(f"{nom} : {sum(m == nom for _, m in seances)} seances")
    print(f"Planning enregistre dans {a.sortie}")


if __name__ == "__main__":
    main()
