"""Trouve les fichiers identiques, meme s'ils ont des noms differents.

Le programme ne supprime rien : il affiche seulement les doublons.
    python doublons.py Images
"""
import argparse
import hashlib
from collections import defaultdict
from pathlib import Path


def empreinte(fichier):
    """Calcule le SHA-256 du contenu, par blocs pour les gros fichiers."""
    calcul = hashlib.sha256()
    with fichier.open("rb") as f:
        while bloc := f.read(1024 * 1024):
            calcul.update(bloc)
    return calcul.hexdigest()


def trouver(dossier):
    """Renvoie une liste de groupes de fichiers identiques."""
    par_taille = defaultdict(list)
    for f in sorted(dossier.rglob("*")):
        if f.is_file() and not f.is_symlink() and f.stat().st_size > 0:
            par_taille[f.stat().st_size].append(f)

    # Deux fichiers de tailles differentes ne peuvent pas etre identiques :
    # on ne lit donc que ceux qui ont la meme taille.
    par_contenu = defaultdict(list)
    for fichiers in par_taille.values():
        if len(fichiers) > 1:
            for f in fichiers:
                try:
                    par_contenu[empreinte(f)].append(f)
                except OSError as erreur:
                    print(f"Illisible, ignore : {f} ({erreur})")
    return [g for g in par_contenu.values() if len(g) > 1]


def main():
    p = argparse.ArgumentParser(description="Trouve les fichiers en double.")
    p.add_argument("dossier", type=Path)
    a = p.parse_args()
    if not a.dossier.is_dir():
        p.error(f"dossier introuvable : {a.dossier}")

    groupes = trouver(a.dossier)
    perdu = 0
    for numero, groupe in enumerate(groupes, 1):
        print(f"\nGroupe {numero} :")
        for f in groupe:
            print(f"  {f}")
        perdu += groupe[0].stat().st_size * (len(groupe) - 1)
    print(f"\n{len(groupes)} groupe(s), {perdu / 1e6:.1f} Mo a recuperer.")


if __name__ == "__main__":
    main()
