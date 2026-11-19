
import unittest
from datetime import date
from decimal import Decimal

from models.facture import (
    Facture,
    TypeFacture,
    StatutFacture
)


class TestFacture(unittest.TestCase):

    def setUp(self):
        self.facture = Facture(
            numero="FAC-001",
            type_facture=TypeFacture.CLIENT,
            tiers="Entreprise ABC",
            montant=Decimal("1000"),
            date_emission=date(2026, 11, 1),
            date_echeance=date(2026, 11, 30),
            description="Prestation informatique"
        )

    def test_creation_facture(self):
        self.assertEqual(self.facture.montant, Decimal("1000"))
        self.assertEqual(self.facture.reste_a_payer, Decimal("1000"))

    def test_paiement_partiel(self):
        self.facture.enregistrer_paiement(Decimal("300"))

        self.assertEqual(
            self.facture.reste_a_payer,
            Decimal("700")
        )

    def test_paiement_total(self):
        self.facture.enregistrer_paiement(Decimal("1000"))

        self.assertEqual(self.facture.reste_a_payer, Decimal("0"))

        self.assertEqual(
            self.facture.obtenir_statut(date(2026, 11, 30)),
            StatutFacture.PAYEE
        )

    def test_paiement_superieur_au_reste(self):
        with self.assertRaises(ValueError):
            self.facture.enregistrer_paiement(Decimal("1200"))

    def test_statut_en_attente(self):
        self.assertEqual(
            self.facture.obtenir_statut(date(2026, 11, 15)),
            StatutFacture.EN_ATTENTE
        )

    def test_statut_partiellement_payee(self):
        self.facture.enregistrer_paiement(Decimal("300"))

        self.assertEqual(
            self.facture.obtenir_statut(date(2026, 11, 15)),
            StatutFacture.PARTIELLEMENT_PAYEE
        )

    def test_statut_en_retard(self):
        self.assertEqual(
            self.facture.obtenir_statut(date(2026, 12, 5)),
            StatutFacture.EN_RETARD
        )

    def test_date_echeance_invalide(self):
        with self.assertRaises(ValueError):
            Facture(
                numero="FAC-002",
                type_facture=TypeFacture.CLIENT,
                tiers="Entreprise XYZ",
                montant=Decimal("500"),
                date_emission=date(2026, 11, 20),
                date_echeance=date(2026, 11, 10),
                description="Prestation"
            )


if __name__ == "__main__":
    unittest.main()
