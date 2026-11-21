
import unittest

from datetime import date
from decimal import Decimal

from models.transaction import (
    Transaction,
    TypeTransaction,
    CategorieTransaction
)


class TestTransaction(unittest.TestCase):

    def test_creation_recette(self):
        transaction = Transaction(
            montant=Decimal("500"),
            type_transaction=TypeTransaction.RECETTE,
            date_operation=date(2026, 11, 18),
            categorie=CategorieTransaction.VENTE,
            description="Vente de produits"
        )

        self.assertEqual(transaction.montant, Decimal("500"))
        self.assertEqual(
            transaction.type_transaction,
            TypeTransaction.RECETTE
        )

    def test_creation_depense(self):
        transaction = Transaction(
            montant=Decimal("200"),
            type_transaction=TypeTransaction.DEPENSE,
            date_operation=date(2026, 11, 18),
            categorie=CategorieTransaction.LOYER,
            description="Paiement du loyer"
        )

        self.assertEqual(transaction.montant, Decimal("200"))
        self.assertEqual(
            transaction.type_transaction,
            TypeTransaction.DEPENSE
        )

    def test_montant_signe_recette(self):
        transaction = Transaction(
            montant=Decimal("500"),
            type_transaction=TypeTransaction.RECETTE,
            date_operation=date(2026, 11, 18),
            categorie=CategorieTransaction.VENTE,
            description="Vente"
        )

        self.assertEqual(
            transaction.obtenir_montant_signe(),
            Decimal("500")
        )

    def test_montant_signe_depense(self):
        transaction = Transaction(
            montant=Decimal("200"),
            type_transaction=TypeTransaction.DEPENSE,
            date_operation=date(2026, 11, 18),
            categorie=CategorieTransaction.LOYER,
            description="Loyer"
        )

        self.assertEqual(
            transaction.obtenir_montant_signe(),
            Decimal("-200")
        )

    def test_montant_negatif_refuse(self):
        with self.assertRaises(ValueError):
            Transaction(
                montant=Decimal("-100"),
                type_transaction=TypeTransaction.DEPENSE,
                date_operation=date(2026, 11, 18),
                categorie=CategorieTransaction.LOYER,
                description="Loyer"
            )


if __name__ == "__main__":
    unittest.main()
