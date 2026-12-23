"""Range les fichiers d'un dossier par type (Images, Documents, Videos...).

Par defaut, le programme montre seulement ce qu'il ferait.
    python ranger.py Downloads              # simulation
    python ranger.py Downloads --appliquer  # deplace les fichiers
    python ranger.py Downloads --annuler    # remet tout en place
"""
import argparse
import json
from pathlib import Path

JOURNAL = ".rangement.json"

CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"],
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".pptx", ".xlsx", ".csv"],
    "Videos": [".mp4", ".mkv", ".mov", ".avi"],
    "Audio": [".mp3", ".wav", ".m4a", ".ogg"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Code": [".py", ".ino", ".js", ".html", ".css", ".c", ".cpp"],
}


def categorie(fichier):
    """Donne le nom du dossier qui correspond a l'extension."""
    for nom, extensions in CATEGORIES.items():
        if fichier.suffix.lower() in extensions:
            return nom
    return "Autres"


def nom_libre(chemin, deja_pris=()):
    """Ajoute (1), (2)... si le nom existe deja : rien n'est ecrase."""
    essai, numero = chemin, 1
    while essai.exists() or essai in deja_pris:
        essai = chemin.with_name(f"{chemin.stem} ({numero}){chemin.suffix}")
        numero += 1
    return essai


def preparer(dossier):
    """Liste les deplacements (source, destination) sans rien toucher."""
    plan, pris = [], set()
    for f in sorted(dossier.iterdir()):
        if f.is_symlink() or not f.is_file() or f.name.startswith("."):
            continue
        destination = nom_libre(dossier / categorie(f) / f.name, pris)
        pris.add(destination)
        plan.append((f, destination))
    return plan


def ecrire_journal(dossier, lignes):
    texte = json.dumps(lignes, ensure_ascii=False, indent=2)
    (dossier / JOURNAL).write_text(texte, encoding="utf-8")


def lire_journal(dossier):
    journal = dossier / JOURNAL
    return json.loads(journal.read_text(encoding="utf-8")) if journal.exists() else []


def appliquer(dossier, plan):
    """Deplace les fichiers et note chaque deplacement pour pouvoir annuler."""
    lignes = lire_journal(dossier)
    for source, destination in plan:
        destination.parent.mkdir(exist_ok=True)
        lignes.append([source.name, str(destination.relative_to(dossier))])
        ecrire_journal(dossier, lignes)
        source.rename(destination)


def annuler(dossier):
    """Remet les fichiers a leur place d'origine. Renvoie leur nombre."""
    nombre = 0
    for ancien, nouveau in reversed(lire_journal(dossier)):
        fichier = dossier / nouveau
        if fichier.exists():
            fichier.rename(nom_libre(dossier / ancien))
            nombre += 1
    (dossier / JOURNAL).unlink(missing_ok=True)
    return nombre


def main():
    p = argparse.ArgumentParser(description="Range un dossier par type de fichier.")
    p.add_argument("dossier", type=Path)
    choix = p.add_mutually_exclusive_group()
    choix.add_argument("--appliquer", action="store_true", help="deplacer les fichiers")
    choix.add_argument("--annuler", action="store_true", help="remettre en place")
    a = p.parse_args()
    if not a.dossier.is_dir():
        p.error(f"dossier introuvable : {a.dossier}")

    if a.annuler:
        print(f"{annuler(a.dossier)} fichier(s) remis en place.")
        return
    plan = preparer(a.dossier)
    for source, destination in plan:
        print(f"{source.name}  ->  {destination.relative_to(a.dossier)}")
    if a.appliquer:
        appliquer(a.dossier, plan)
        print(f"{len(plan)} fichier(s) ranges.")
    else:
        print(f"Simulation : {len(plan)} fichier(s). Ajoute --appliquer pour ranger.")


if __name__ == "__main__":
    main()
