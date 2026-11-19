
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from enum import Enum


class TypeTransaction(Enum):
    RECETTE = "recette"
    DEPENSE = "depense"



class CategorieTransaction(Enum):
    VENTE = "Vente"
    SALAIRE = "Salaire"
    LOYER = "Loyer"
    FOURNISSEUR = "Fournisseur"
    ELECTRICITE = "Electricite"
    TRANSPORT = "Transport"
    IMPOT = "Impot"
    AUTRE = "Autre"




@dataclass
class Transaction:
    montant: Decimal
    type_transaction: TypeTransaction
    date_operation: date
    categorie: CategorieTransaction
    description: str

    def __post_init__(self):
        try:
            self.montant = Decimal(str(self.montant))
        except (InvalidOperation, ValueError):
            raise ValueError("Le montant doit être numérique.")

        if not self.montant.is_finite() or self.montant <= 0:
            raise ValueError("Le montant doit être positif.")

        if not isinstance(self.type_transaction, TypeTransaction):
            raise ValueError("Type de transaction invalide.")

        if not isinstance(self.categorie, CategorieTransaction):
            raise ValueError("Catégorie de transaction invalide.")

        if not isinstance(self.date_operation, date):
            raise ValueError("La date est invalide.")

        self.description = self.description.strip()

        if not self.description:
            raise ValueError("La description est obligatoire.")

    def obtenir_montant_signe(self) -> Decimal:
        if self.type_transaction == TypeTransaction.RECETTE:
            return self.montant

        return -self.montant
    
    