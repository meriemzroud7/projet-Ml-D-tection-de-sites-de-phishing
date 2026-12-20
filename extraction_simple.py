"""
extraction_simple.py
Transforme le TEXTE d'une adresse web (URL) en quelques nombres que le modèle comprend.
On ne visite jamais le site : on regarde seulement comment l'adresse est écrite.
"""
import re

# Mots qu'on trouve souvent dans les adresses de phishing
MOTS_SUSPECTS = ["login", "signin", "verify", "secure", "account", "update", "confirm",
                 "bank", "paypal", "password", "wallet", "support", "free", "bonus"]

# Les variables données au modèle (toujours dans cet ordre)
COLONNES = ["longueur_url", "longueur_domaine", "nb_points", "nb_tirets", "nb_chiffres",
            "nb_sous_domaines", "a_arobase", "est_https", "domaine_est_ip",
            "nb_mots_suspects", "nb_caracteres_speciaux", "profondeur_chemin", "nb_parametres"]


def nettoyer(url):
    """Ajoute http:// si l'adresse n'a pas de début (https:// ou http://)."""
    url = str(url).strip()
    if not re.match(r"^[a-zA-Z]+://", url):
        url = "http://" + url
    return url


def domaine_de(url):
    """Retourne le domaine (la partie entre // et le premier /), sans 'www.'."""
    url = nettoyer(url)
    domaine = url.split("//", 1)[1].split("/")[0].split("?")[0].split(":")[0].lower()
    return domaine[4:] if domaine.startswith("www.") else domaine


def caracteristiques(url):
    """Retourne un dictionnaire {nom: valeur} pour une adresse."""
    url = nettoyer(url)
    domaine = domaine_de(url)
    chemin = url.split("//", 1)[1].split("?")[0]
    chemin = chemin.split("/", 1)[1] if "/" in chemin else ""

    est_ip = bool(re.match(r"^\d{1,3}(\.\d{1,3}){3}$", domaine))
    morceaux = domaine.split(".")

    return {
        "longueur_url": len(url),
        "longueur_domaine": len(domaine),
        "nb_points": url.count("."),
        "nb_tirets": domaine.count("-"),
        "nb_chiffres": sum(c.isdigit() for c in url),
        "nb_sous_domaines": 0 if est_ip else max(len(morceaux) - 2, 0),
        "a_arobase": int("@" in url),
        "est_https": int(url.startswith("https://")),
        "domaine_est_ip": int(est_ip),
        "nb_mots_suspects": sum(mot in url.lower() for mot in MOTS_SUSPECTS),
        "nb_caracteres_speciaux": sum(not c.isalnum() for c in url),
        "profondeur_chemin": len([p for p in chemin.split("/") if p]),
        "nb_parametres": url.count("=") + url.count("&"),
    }


def indices(url):
    """Liste de remarques simples en français, pour expliquer le résultat à l'utilisateur."""
    c = caracteristiques(url)
    remarques = []
    if c["domaine_est_ip"]:
        remarques.append("L'adresse utilise un numéro IP au lieu d'un nom de site.")
    if c["a_arobase"]:
        remarques.append("L'adresse contient « @ » : ce qui précède peut cacher le vrai site.")
    if not c["est_https"]:
        remarques.append("La connexion n'est pas sécurisée (pas de HTTPS).")
    if c["nb_sous_domaines"] >= 3:
        remarques.append("L'adresse contient beaucoup de sous-domaines.")
    if c["longueur_url"] > 75:
        remarques.append("L'adresse est très longue.")
    if c["nb_tirets"] >= 2:
        remarques.append("Le nom du site contient plusieurs tirets.")
    if c["nb_mots_suspects"] > 0:
        remarques.append("L'adresse contient des mots souvent utilisés dans le phishing (login, secure, verify...).")
    return remarques
