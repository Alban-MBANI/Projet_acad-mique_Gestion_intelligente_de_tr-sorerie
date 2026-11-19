
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from models.compte_bancaire import CompteBancaire
from models.transaction import (
    Transaction,
    TypeTransaction,
    CategorieTransaction
)
from models.facture import Facture, TypeFacture
from services.gestion_tresorerie import GestionTresorerie
from services.analyse_tresorerie import AnalyseTresorerie
from services.persistance_json import PersistanceJSON


CHEMIN_DONNEES = Path("data/smartcash.json")


def charger_donnees():
    """Charge les données existantes ou crée un compte initial."""

    if CHEMIN_DONNEES.exists():
        return PersistanceJSON.charger(CHEMIN_DONNEES)

    compte = CompteBancaire(
        numero="001",
        nom="Compte professionnel",
        solde_initial=Decimal("10000")
    )

    return compte, []


def sauvegarder_donnees(compte, factures):
    """Enregistre le compte et les factures dans le fichier JSON."""

    PersistanceJSON.sauvegarder(
        compte,
        factures,
        CHEMIN_DONNEES
    )

    print("\nDonnées sauvegardées avec succès.")


def lire_montant(message):
    """Demande un montant positif à l'utilisateur."""

    while True:
        saisie = input(message).replace(",", ".")

        try:
            montant = Decimal(saisie)

            if not montant.is_finite() or montant <= 0:
                print("Le montant doit être positif et fini.")
                continue

            return montant

        except InvalidOperation:
            print("Montant invalide. Exemple : 1250.50")


def lire_date(message):
    """Demande une date au format AAAA-MM-JJ."""

    while True:
        saisie = input(message)

        try:
            return date.fromisoformat(saisie)

        except ValueError:
            print("Date invalide. Exemple : 2026-11-18")


def afficher_menu():
    print("\n" + "=" * 45)
    print("             SMARTCASH")
    print("       GESTION DE TRESORERIE")
    print("=" * 45)
    print("1. Consulter le solde bancaire")
    print("2. Ajouter une recette")
    print("3. Ajouter une dépense")
    print("4. Créer une facture")
    print("5. Enregistrer un règlement")
    print("6. Consulter les factures")
    print("7. Analyser la trésorerie")
    print("8. Sauvegarder les données")
    print("9. Quitter")
    print("=" * 45)


def consulter_solde(compte):
    print("\n--- SOLDE BANCAIRE ---")
    print(f"Compte : {compte.nom}")
    print(f"Numéro : {compte.numero}")
    print(f"Solde initial : {compte.solde_initial} €")
    print(f"Solde actuel : {compte.solde} €")

    print("\nHistorique des transactions :")

    if not compte.transactions:
        print("Aucune transaction enregistrée.")
        return

    for transaction in compte.transactions:
        print(
            f"{transaction.date_operation} | "
            f"{transaction.type_transaction.value} | "
            f"{transaction.montant} € | "
            f"{transaction.description}"
        )


def ajouter_mouvement(compte, type_transaction):
    print("\n--- NOUVELLE TRANSACTION ---")

    montant = lire_montant("Montant en euros : ")
    date_operation = lire_date("Date (AAAA-MM-JJ) : ")

    categories = list(CategorieTransaction)

    print("\nCatégories disponibles :")
    for index, categorie in enumerate(categories, start=1):
        print(f"{index}. {categorie.value}")

    try:
        choix = int(input("Choisir une catégorie : "))
        categorie = categories[choix - 1]

    except (ValueError, IndexError):
        print("Catégorie invalide. Opération annulée.")
        return

    description = input("Description : ").strip()

    try:
        transaction = Transaction(
            montant=montant,
            type_transaction=type_transaction,
            date_operation=date_operation,
            categorie=categorie,
            description=description
        )

        compte.ajouter_transaction(transaction)
        print("Transaction ajoutée avec succès.")

    except (ValueError, TypeError) as erreur:
        print(f"Impossible d'ajouter la transaction : {erreur}")


def creer_facture(factures):
    print("\n--- CREATION D'UNE FACTURE ---")
    print("1. Facture client")
    print("2. Facture fournisseur")

    choix = input("Votre choix : ")

    if choix == "1":
        type_facture = TypeFacture.CLIENT
    elif choix == "2":
        type_facture = TypeFacture.FOURNISSEUR
    else:
        print("Choix invalide.")
        return

    numero = input("Numéro de facture : ")
    tiers = input("Nom du client ou fournisseur : ").strip()
    montant = lire_montant("Montant de la facture : ")
    date_emission = lire_date("Date d'émission (AAAA-MM-JJ) : ")
    date_echeance = lire_date("Date d'échéance (AAAA-MM-JJ) : ")
    description = input("Description : ")

    try:
        facture = Facture(
            numero=numero,
            type_facture=type_facture,
            tiers=tiers,
            montant=montant,
            date_emission=date_emission,
            date_echeance=date_echeance,
            description=description
        )

        if any(f.numero == facture.numero for f in factures):
            print("Ce numéro de facture existe déjà.")
            return

        factures.append(facture)
        print("Facture créée avec succès.")

    except (ValueError, TypeError) as erreur:
        print(f"Impossible de créer la facture : {erreur}")


def afficher_factures(factures):
    print("\n--- LISTE DES FACTURES ---")

    if not factures:
        print("Aucune facture enregistrée.")
        return

    for facture in factures:
        statut = facture.obtenir_statut(date.today())

        print(
            f"\nNuméro : {facture.numero}"
            f"\nType : {facture.type_facture.value}"
            f"\nTiers : {facture.tiers}"
            f"\nMontant : {facture.montant} €"
            f"\nDéjà payé : {facture.montant_paye} €"
            f"\nReste à payer : {facture.reste_a_payer} €"
            f"\nÉchéance : {facture.date_echeance}"
            f"\nStatut : {statut.value}"
        )


def enregistrer_reglement(compte, factures):
    print("\n--- ENREGISTRER UN REGLEMENT ---")

    if not factures:
        print("Aucune facture disponible.")
        return

    for index, facture in enumerate(factures, start=1):
        print(
            f"{index}. {facture.numero} | "
            f"{facture.tiers} | "
            f"Reste : {facture.reste_a_payer} €"
        )

    try:
        choix = int(input("Choisir une facture : "))
        facture = factures[choix - 1]

    except (ValueError, IndexError):
        print("Sélection invalide.")
        return

    if facture.reste_a_payer == 0:
        print("Cette facture est déjà entièrement payée.")
        return

    montant = lire_montant("Montant du règlement : ")
    date_reglement = lire_date("Date du règlement (AAAA-MM-JJ) : ")

    gestion = GestionTresorerie()

    try:
        gestion.enregistrer_reglement(
            facture,
            compte,
            montant,
            date_reglement
        )

        print("Règlement enregistré avec succès.")

    except (ValueError, TypeError) as erreur:
        print(f"Règlement refusé : {erreur}")


def analyser_tresorerie(compte, factures):
    print("\n--- ANALYSE DE TRESORERIE ---")

    analyse = AnalyseTresorerie()

    rapport = analyse.generer_rapport(
        compte=compte,
        factures=factures,
        date_reference=date.today(),
        horizon_jours=30
    )

    print(f"Solde actuel : {rapport['solde_actuel']} €")
    print(f"Total des recettes : {rapport['total_recettes']} €")
    print(f"Total des dépenses : {rapport['total_depenses']} €")

    print("\nPrévisions sur 30 jours :")
    print(
        f"Encaissements prévus : "
        f"{rapport['encaissements_previsionnels']} €"
    )
    print(
        f"Décaissements prévus : "
        f"{rapport['decaissements_previsionnels']} €"
    )
    print(
        f"Solde prévisionnel : "
        f"{rapport['solde_previsionnel']} €"
    )

    print("\nFactures en retard :")

    if rapport["factures_en_retard"]:
        for facture in rapport["factures_en_retard"]:
            print(
                f"{facture.numero} - {facture.tiers} - "
                f"{facture.reste_a_payer} €"
            )
    else:
        print("Aucune facture en retard.")


def main():
    try:
        compte, factures = charger_donnees()

    except (ValueError, KeyError, TypeError) as erreur:
        print(f"Erreur lors du chargement des données : {erreur}")
        return

    while True:
        afficher_menu()
        choix = input("Choisissez une option : ").strip()

        if choix == "1":
            consulter_solde(compte)

        elif choix == "2":
            ajouter_mouvement(compte, TypeTransaction.RECETTE)

        elif choix == "3":
            ajouter_mouvement(compte, TypeTransaction.DEPENSE)

        elif choix == "4":
            creer_facture(factures)

        elif choix == "5":
            enregistrer_reglement(compte, factures)

        elif choix == "6":
            afficher_factures(factures)

        elif choix == "7":
            analyser_tresorerie(compte, factures)

        elif choix == "8":
            try:
                sauvegarder_donnees(compte, factures)
            except OSError as erreur:
                print(f"Erreur de sauvegarde : {erreur}")

        elif choix == "9":
            try:
                sauvegarder_donnees(compte, factures)
                print("Merci d'avoir utilisé SmartCash.")
                break
            except OSError as erreur:
                print(f"Erreur de sauvegarde : {erreur}")
                print("Le programme reste ouvert.")

        else:
            print("Choix invalide. Sélectionnez un nombre de 1 à 9.")


if __name__ == "__main__":
    main()

