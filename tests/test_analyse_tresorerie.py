
import unittest
from datetime import date
from decimal import Decimal

from models.compte_bancaire import CompteBancaire
from models.facture import Facture, TypeFacture
from models.transaction import (
    Transaction,
    TypeTransaction,
    CategorieTransaction
)
from services.analyse_tresorerie import AnalyseTresorerie


class TestAnalyseTresorerie(unittest.TestCase):

    def setUp(self):
        self.compte = CompteBancaire(
            numero="001",
            nom="Compte professionnel",
            solde_initial=Decimal("10000")
        )

        self.compte.ajouter_transaction(
            Transaction(
                montant=Decimal("2000"),
                type_transaction=TypeTransaction.RECETTE,
                date_operation=date(2026, 11, 10),
                categorie=CategorieTransaction.VENTE,
                description="Vente de services"
            )
        )

        self.compte.ajouter_transaction(
            Transaction(
                montant=Decimal("500"),
                type_transaction=TypeTransaction.DEPENSE,
                date_operation=date(2026, 11, 12),
                categorie=CategorieTransaction.FOURNISSEUR,
                description="Achat de matériel"
            )
        )

        self.facture_client = Facture(
            numero="FAC-CLIENT-001",
            type_facture=TypeFacture.CLIENT,
            tiers="Entreprise ABC",
            montant=Decimal("3000"),
            date_emission=date(2026, 11, 1),
            date_echeance=date(2026, 11, 25),
            description="Prestation"
        )

        self.facture_fournisseur = Facture(
            numero="FAC-FOURN-001",
            type_facture=TypeFacture.FOURNISSEUR,
            tiers="Fournisseur XYZ",
            montant=Decimal("1500"),
            date_emission=date(2026, 11, 1),
            date_echeance=date(2026, 12, 5),
            description="Matériel"
        )

        self.analyse = AnalyseTresorerie()

    def test_solde_previsionnel(self):
        rapport = self.analyse.generer_rapport(
            self.compte,
            [self.facture_client, self.facture_fournisseur],
            date(2026, 11, 18),
            30
        )

        # Solde actuel = 10 000 + 2 000 - 500 = 11 500
        # Prévision = 11 500 + 3 000 - 1 500 = 13 000
        self.assertEqual(
            rapport["solde_previsionnel"],
            Decimal("13000")
        )

    def test_total_recettes_et_depenses(self):
        rapport = self.analyse.generer_rapport(
            self.compte,
            [],
            date(2026, 11, 18),
            30
        )

        self.assertEqual(
            rapport["total_recettes"],
            Decimal("2000")
        )

        self.assertEqual(
            rapport["total_depenses"],
            Decimal("500")
        )

    def test_facture_en_retard(self):
        facture = Facture(
            numero="FAC-RETARD",
            type_facture=TypeFacture.CLIENT,
            tiers="Client en retard",
            montant=Decimal("500"),
            date_emission=date(2026, 10, 1),
            date_echeance=date(2026, 11, 10),
            description="Prestation"
        )

        rapport = self.analyse.generer_rapport(
            self.compte,
            [facture],
            date(2026, 11, 18),
            30
        )

        self.assertEqual(
            len(rapport["factures_en_retard"]),
            1
        )

    def test_facture_hors_horizon(self):
        rapport = self.analyse.generer_rapport(
            self.compte,
            [self.facture_fournisseur],
            date(2026, 11, 18),
            10
        )

        self.assertEqual(
            rapport["decaissements_previsionnels"],
            Decimal("0")
        )

    def test_horizon_negatif(self):
        with self.assertRaises(ValueError):
            self.analyse.generer_rapport(
                self.compte,
                [],
                date(2026, 11, 18),
                -10
            )


if __name__ == "__main__":
    unittest.main()
