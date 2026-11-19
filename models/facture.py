
from datetime import date
from decimal import Decimal, InvalidOperation
from enum import Enum


class TypeFacture(Enum):
    CLIENT = "Client"
    FOURNISSEUR = "Fournisseur"


class StatutFacture(Enum):
    EN_ATTENTE = "En attente"
    PARTIELLEMENT_PAYEE = "Partiellement payée"
    PAYEE = "Payée"
    EN_RETARD = "En retard"


class Facture:
    def __init__(
        self,
        numero: str,
        type_facture: TypeFacture,
        tiers: str,
        montant: Decimal,
        date_emission: date,
        date_echeance: date,
        description: str
    ):
        self._numero = numero.strip()
        self._type_facture = type_facture
        self._tiers = tiers.strip()
        self._montant = self._convertir_en_decimal(montant)
        self._date_emission = date_emission
        self._date_echeance = date_echeance
        self._description = description.strip()
        self._montant_paye = Decimal("0")

        self._verifier_donnees()

    @staticmethod
    def _convertir_en_decimal(valeur) -> Decimal:
        try:
            montant = Decimal(str(valeur))
        except (InvalidOperation, ValueError):
            raise ValueError("Le montant doit être un nombre valide.")

        if not montant.is_finite():
            raise ValueError("Le montant doit être un nombre fini.")

        return montant

    def _verifier_donnees(self):
        if not self._numero:
            raise ValueError("Le numéro de facture est obligatoire.")

        if not isinstance(self._type_facture, TypeFacture):
            raise ValueError("Le type de facture est invalide.")

        if not self._tiers:
            raise ValueError("Le client ou fournisseur est obligatoire.")

        if self._montant <= 0:
            raise ValueError("Le montant de la facture doit être positif.")

        if not isinstance(self._date_emission, date):
            raise ValueError("La date d'émission est invalide.")

        if not isinstance(self._date_echeance, date):
            raise ValueError("La date d'échéance est invalide.")

        if self._date_echeance < self._date_emission:
            raise ValueError(
                "La date d'échéance ne peut pas précéder la date d'émission."
            )

        if not self._description:
            raise ValueError("La description est obligatoire.")

    @property
    def numero(self):
        return self._numero

    @property
    def type_facture(self):
        return self._type_facture

    @property
    def tiers(self):
        return self._tiers

    @property
    def montant(self):
        return self._montant

    @property
    def montant_paye(self):
        return self._montant_paye

    @property
    def reste_a_payer(self):
        return self._montant - self._montant_paye

    @property
    def date_echeance(self):
        return self._date_echeance

    
    @property
    def date_emission(self):
        return self._date_emission

    @property
    def description(self):
        return self._description


    def enregistrer_paiement(self, montant):
        montant = self._convertir_en_decimal(montant)

        if montant <= 0:
            raise ValueError("Le paiement doit être positif.")

        if montant > self.reste_a_payer:
            raise ValueError(
                "Le paiement dépasse le montant restant à payer."
            )

        self._montant_paye += montant

    def obtenir_statut(self, a_la_date=None) -> StatutFacture:
        if a_la_date is None:
            a_la_date = date.today()

        if not isinstance(a_la_date, date):
            raise ValueError("La date de référence est invalide.")

        if self.reste_a_payer == 0:
            return StatutFacture.PAYEE

        if a_la_date > self._date_echeance:
            return StatutFacture.EN_RETARD

        if self._montant_paye > 0:
            return StatutFacture.PARTIELLEMENT_PAYEE

        return StatutFacture.EN_ATTENTE
