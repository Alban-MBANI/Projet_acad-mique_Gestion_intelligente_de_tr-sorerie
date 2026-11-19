
from datetime import date, timedelta
from decimal import Decimal

from models.compte_bancaire import CompteBancaire
from models.facture import Facture, TypeFacture
from models.transaction import TypeTransaction


class AnalyseTresorerie:

    def generer_rapport(
        self,
        compte: CompteBancaire,
        factures: list,
        date_reference: date,
        horizon_jours: int = 30
    ) -> dict:

        # Vérification des paramètres
        if not isinstance(compte, CompteBancaire):
            raise TypeError("Un compte bancaire valide est nécessaire.")

        if not isinstance(factures, list):
            raise TypeError("Les factures doivent être dans une liste.")

        if not all(isinstance(f, Facture) for f in factures):
            raise TypeError("La liste contient une facture invalide.")

        if not isinstance(date_reference, date):
            raise ValueError("La date de référence est invalide.")

        if not isinstance(horizon_jours, int) or isinstance(horizon_jours, bool):
            raise ValueError("L'horizon doit être un nombre entier.")

        if horizon_jours < 0:
            raise ValueError("L'horizon ne peut pas être négatif.")

        date_fin = date_reference + timedelta(days=horizon_jours)

        # 1. Analyser les mouvements bancaires
        total_recettes = sum(
            (
                t.montant
                for t in compte.transactions
                if t.type_transaction == TypeTransaction.RECETTE
            ),
            Decimal("0")
        )

        total_depenses = sum(
            (
                t.montant
                for t in compte.transactions
                if t.type_transaction == TypeTransaction.DEPENSE
            ),
            Decimal("0")
        )

        # 2. Identifier les factures encore à régler
        factures_a_encaisser = [
            f for f in factures
            if (
                f.type_facture == TypeFacture.CLIENT
                and f.reste_a_payer > 0
                and f.date_echeance <= date_fin
            )
        ]

        factures_a_payer = [
            f for f in factures
            if (
                f.type_facture == TypeFacture.FOURNISSEUR
                and f.reste_a_payer > 0
                and f.date_echeance <= date_fin
            )
        ]

        encaissements_previsionnels = sum(
            (f.reste_a_payer for f in factures_a_encaisser),
            Decimal("0")
        )

        decaissements_previsionnels = sum(
            (f.reste_a_payer for f in factures_a_payer),
            Decimal("0")
        )

        # 3. Calculer le solde prévisionnel
        solde_actuel = compte.solde

        solde_previsionnel = (
            solde_actuel
            + encaissements_previsionnels
            - decaissements_previsionnels
        )

        # 4. Identifier les factures en retard
        factures_en_retard = [
            f for f in factures
            if (
                f.reste_a_payer > 0
                and f.obtenir_statut(date_reference).value == "En retard"
            )
        ]

        return {
            "date_reference": date_reference,
            "date_fin": date_fin,
            "solde_actuel": solde_actuel,
            "total_recettes": total_recettes,
            "total_depenses": total_depenses,
            "encaissements_previsionnels": encaissements_previsionnels,
            "decaissements_previsionnels": decaissements_previsionnels,
            "solde_previsionnel": solde_previsionnel,
            "factures_en_retard": factures_en_retard
        }
