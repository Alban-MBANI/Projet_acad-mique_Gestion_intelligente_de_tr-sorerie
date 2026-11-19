
import unittest
from datetime import date
from decimal import Decimal

from models.compte_bancaire import CompteBancaire
from models.facture import Facture, TypeFacture
from services.gestion_tresorerie import GestionTresorerie
from models.transaction import TypeTransaction, CategorieTransaction


class TestGestionTresorerie(unittest.TestCase):

    def setUp(self):
        self.compte = CompteBancaire(
            numero="001",
            nom="Compte professionnel",
            solde_initial=Decimal("10000")
        )

        self.gestion = GestionTresorerie()

        self.facture_client = Facture(
            numero="FAC-CLIENT-001",
            type_facture=TypeFacture.CLIENT,
            tiers="Entreprise ABC",
            montant=Decimal("1500"),
            date_emission=date(2026, 11, 1),
            date_echeance=date(2026, 11, 30),
            description="Prestation informatique"
        )

        self.facture_fournisseur = Facture(
            numero="FAC-FOURN-001",
            type_facture=TypeFacture.FOURNISSEUR,
            tiers="Fournisseur XYZ",
            montant=Decimal("800"),
            date_emission=date(2026, 11, 1),
            date_echeance=date(2026, 11, 30),
            description="Achat de matériel"
        )

    def test_paiement_client(self):
        self.gestion.enregistrer_reglement(
            self.facture_client,
            self.compte,
            Decimal("500"),
            date(2026, 11, 18)
        )

        self.assertEqual(self.compte.solde, Decimal("10500"))
        self.assertEqual(
            self.facture_client.reste_a_payer,
            Decimal("1000")
        )

    def test_paiement_fournisseur(self):
        self.gestion.enregistrer_reglement(
            self.facture_fournisseur,
            self.compte,
            Decimal("200"),
            date(2026, 11, 18)
        )

        self.assertEqual(self.compte.solde, Decimal("9800"))
        self.assertEqual(
            self.facture_fournisseur.reste_a_payer,
            Decimal("600")
        )

    def test_type_transaction_client(self):
        transaction = self.gestion.enregistrer_reglement(
            self.facture_client,
            self.compte,
            Decimal("500"),
            date(2026, 11, 18)
        )

        self.assertEqual(
            transaction.type_transaction,
            TypeTransaction.RECETTE
        )

        self.assertEqual(
            transaction.categorie,
            CategorieTransaction.VENTE
        )

    def test_type_transaction_fournisseur(self):
        transaction = self.gestion.enregistrer_reglement(
            self.facture_fournisseur,
            self.compte,
            Decimal("200"),
            date(2026, 11, 18)
        )

        self.assertEqual(
            transaction.type_transaction,
            TypeTransaction.DEPENSE
        )

        self.assertEqual(
            transaction.categorie,
            CategorieTransaction.FOURNISSEUR
        )

    def test_refus_paiement_superieur_au_reste(self):
        with self.assertRaises(ValueError):
            self.gestion.enregistrer_reglement(
                self.facture_client,
                self.compte,
                Decimal("2000"),
                date(2026, 11, 18)
            )

        # Aucun mouvement bancaire ne doit être enregistré.
        self.assertEqual(self.compte.solde, Decimal("10000"))
        self.assertEqual(self.facture_client.montant_paye, Decimal("0"))


if __name__ == "__main__":
    unittest.main()
