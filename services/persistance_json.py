
import json
from pathlib import Path
from datetime import date
from decimal import Decimal

from models.compte_bancaire import CompteBancaire
from models.transaction import (
    Transaction,
    TypeTransaction,
    CategorieTransaction
)
from models.facture import Facture, TypeFacture


class PersistanceJSON:

    @staticmethod
    def sauvegarder(compte, factures, chemin):
        if not isinstance(compte, CompteBancaire):
            raise TypeError("Un compte bancaire valide est nécessaire.")

        if not all(isinstance(f, Facture) for f in factures):
            raise TypeError("La liste contient une facture invalide.")

        donnees = {
            "compte": {
                "numero": compte.numero,
                "nom": compte.nom,
                "solde_initial": str(compte.solde_initial),
                "transactions": [
                    {
                        "montant": str(t.montant),
                        "type_transaction": t.type_transaction.value,
                        "date_operation": t.date_operation.isoformat(),
                        "categorie": t.categorie.value,
                        "description": t.description
                    }
                    for t in compte.transactions
                ]
            },
            "factures": [
                {
                    "numero": f.numero,
                    "type_facture": f.type_facture.value,
                    "tiers": f.tiers,
                    "montant": str(f.montant),
                    "date_emission": f.date_emission.isoformat(),
                    "date_echeance": f.date_echeance.isoformat(),
                    "description": f.description,
                    "montant_paye": str(f.montant_paye)
                }
                for f in factures
            ]
        }

        chemin = Path(chemin)
        chemin.parent.mkdir(parents=True, exist_ok=True)

        with chemin.open("w", encoding="utf-8") as fichier:
            json.dump(
                donnees,
                fichier,
                indent=4,
                ensure_ascii=False
            )

    @staticmethod
    def charger(chemin):
        chemin = Path(chemin)

        with chemin.open("r", encoding="utf-8") as fichier:
            donnees = json.load(fichier)

        donnees_compte = donnees["compte"]

        compte = CompteBancaire(
            numero=donnees_compte["numero"],
            nom=donnees_compte["nom"],
            solde_initial=Decimal(donnees_compte["solde_initial"])
        )

        # Reconstruire les transactions bancaires
        for t in donnees_compte["transactions"]:
            transaction = Transaction(
                montant=Decimal(t["montant"]),
                type_transaction=TypeTransaction(
                    t["type_transaction"]
                ),
                date_operation=date.fromisoformat(
                    t["date_operation"]
                ),
                categorie=CategorieTransaction(t["categorie"]),
                description=t["description"]
            )

            compte.ajouter_transaction(transaction)

        # Reconstruire les factures
        factures = []

        for f in donnees["factures"]:
            facture = Facture(
                numero=f["numero"],
                type_facture=TypeFacture(f["type_facture"]),
                tiers=f["tiers"],
                montant=Decimal(f["montant"]),
                date_emission=date.fromisoformat(
                    f["date_emission"]
                ),
                date_echeance=date.fromisoformat(
                    f["date_echeance"]
                ),
                description=f["description"]
            )

            montant_deja_paye = Decimal(f["montant_paye"])

            if montant_deja_paye > 0:
                facture.enregistrer_paiement(montant_deja_paye)

            factures.append(facture)

        return compte, factures
