
import unittest
import tempfile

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
from services.persistance_json import PersistanceJSON


class TestPersistanceJSON(unittest.TestCase):

    def setUp(self):
        self.dossier_temporaire = tempfile.TemporaryDirectory()
        self.chemin = (
            Path(self.dossier_temporaire.name) / "data" / "smartcash.json"
        )

        self.compte = CompteBancaire(
            numero="001",
            nom="Compte professionnel",
            solde_initial=Decimal("10000")
        )

        self.compte.ajouter_transaction(
            Transaction(
                montant=Decimal("500"),
                type_transaction=TypeTransaction.RECETTE,
                date_operation=date(2026, 11, 18),
                categorie=CategorieTransaction.VENTE,
                description="Vente de services"
            )
        )

        self.facture = Facture(
            numero="FAC-001",
            type_facture=TypeFacture.CLIENT,
            tiers="Entreprise ABC",
            montant=Decimal("1500"),
            date_emission=date(2026, 11, 1),
            date_echeance=date(2026, 11, 30),
            description="Prestation informatique"
        )

        self.facture.enregistrer_paiement(Decimal("500"))

    def tearDown(self):
        self.dossier_temporaire.cleanup()

    def test_sauvegarde_cree_fichier(self):
        PersistanceJSON.sauvegarder(
            self.compte,
            [self.facture],
            self.chemin
        )

        self.assertTrue(self.chemin.exists())

    def test_chargement_retrouve_les_donnees(self):
        PersistanceJSON.sauvegarder(
            self.compte,
            [self.facture],
            self.chemin
        )

        compte_charge, factures_chargees = (
            PersistanceJSON.charger(self.chemin)
        )

        self.assertEqual(compte_charge.solde, Decimal("10500"))
        self.assertEqual(len(compte_charge.transactions), 1)
        self.assertEqual(len(factures_chargees), 1)

        self.assertEqual(
            factures_chargees[0].montant_paye,
            Decimal("500")
        )

        self.assertEqual(
            factures_chargees[0].reste_a_payer,
            Decimal("1000")
        )

    def test_fichier_inexistant(self):
        with self.assertRaises(FileNotFoundError):
            PersistanceJSON.charger(
                self.chemin / "inexistant.json"
            )


if __name__ == "__main__":
    unittest.main()
