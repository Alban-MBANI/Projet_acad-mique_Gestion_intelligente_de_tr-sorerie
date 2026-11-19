
import unittest

from datetime import date
from decimal import Decimal

from models.compte_bancaire import CompteBancaire
from models.transaction import Transaction, TypeTransaction, CategorieTransaction


class TestCompteBancaire(unittest.TestCase):

    def setUp(self):
        """Prépare un compte avant chaque test."""

        self.compte = CompteBancaire(
            numero="FR001",
            nom="Compte principal",
            solde_initial=10000
        )

    def test_creation_compte(self):
        self.assertEqual(self.compte.numero, "FR001")
        self.assertEqual(self.compte.nom, "Compte principal")
        self.assertEqual(self.compte.solde, Decimal("10000"))

    def test_ajouter_recette(self):
        recette = Transaction(
            montant=3000,
            type_transaction=TypeTransaction.RECETTE,
            date_operation=date(2026, 11, 18),
            categorie=CategorieTransaction.VENTE,  # Utilisation de l'Enum
            description="Paiement client"
        )

        self.compte.ajouter_transaction(recette)

        self.assertEqual(self.compte.solde, Decimal("13000"))

    def test_ajouter_depense(self):
        depense = Transaction(
            montant=2000,
            type_transaction=TypeTransaction.DEPENSE,
            date_operation=date(2026, 11, 18),
            categorie=CategorieTransaction.LOYER,  # Utilisation de l'Enum
            description="Paiement loyer"
        )

        self.compte.ajouter_transaction(depense)

        self.assertEqual(self.compte.solde, Decimal("8000"))

    def test_historique_transactions(self):
        recette = Transaction(
            montant=1000,
            type_transaction=TypeTransaction.RECETTE,
            date_operation=date(2026, 11, 18),
            categorie=CategorieTransaction.VENTE,  # Utilisation de l'Enum
            description="Vente produit"
        )

        self.compte.ajouter_transaction(recette)

        self.assertEqual(len(self.compte.transactions), 1)

    def test_transaction_invalide(self):
        with self.assertRaises(TypeError):
            self.compte.ajouter_transaction("1000")

    def test_solde_initial_negatif(self):
        with self.assertRaises(ValueError):
            CompteBancaire("FR002", "Secondaire", -500)


if __name__ == "__main__":
    unittest.main()
    