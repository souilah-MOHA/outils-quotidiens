# Outils quotidiens

Trois petits programmes Python qui font gagner du temps sur l'ordinateur.
Aucune bibliothèque à installer, aucune connexion Internet : tes fichiers restent chez toi.

*Three small Python tools that save time: sort a folder, find duplicate files, and build a study schedule. No dependencies, works offline.*

| Outil | Ce qu'il fait |
|---|---|
| `ranger.py` | Range un dossier en Images, Documents, Vidéos, etc. |
| `doublons.py` | Trouve les fichiers identiques, même avec des noms différents |
| `planning.py` | Crée un planning de révision pour Google Agenda ou Outlook |

## Installation

Il faut Python 3.9 ou plus récent. Télécharge le projet (**Code > Download ZIP**), puis ouvre un terminal dans le dossier.

## Utilisation

### Ranger un dossier

```bash
python ranger.py "C:\Users\moi\Downloads"              # montre sans rien toucher
python ranger.py "C:\Users\moi\Downloads" --appliquer  # range
python ranger.py "C:\Users\moi\Downloads" --annuler    # remet en place
```

Un fichier n'est jamais écrasé : si le nom existe déjà, le programme ajoute `(1)`.

### Trouver les doublons

```bash
python doublons.py "C:\Users\moi\Pictures"
```

Le programme affiche les doublons et la place perdue. Il ne supprime rien.

### Créer un planning de révision

```bash
python planning.py 2027-05-10 Maths:4 Physique:3 Anglais:2 --debut 2027-04-01
```

Le nombre après chaque matière est son coefficient. Importe ensuite `planning.ics` dans ton agenda.
Options : `--par-jour 3` (séances par jour) et `--heure 17` (heure de la première séance).

## Comment ça marche

- **Doublons** : le programme compare d'abord les tailles, puis l'empreinte SHA-256 des fichiers de même taille. Il lit donc beaucoup moins de données.
- **Planning** : à chaque séance, chaque matière gagne des points selon son coefficient. Celle qui en a le plus est choisie. Les matières sont ainsi bien mélangées.

## Tests

```bash
python -m unittest -v
```

## Auteur

Mohammed Souilah, étudiant en CPGE TSI à Oujda (Maroc). Projet réalisé avec l'aide de Claude (IA).

Licence MIT.
