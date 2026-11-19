
from datetime import date
from decimal import Decimal, InvalidOperation

from models.compte_bancaire import CompteBancaire
from models.facture import Facture, TypeFacture
from models.transaction import (
    Transaction,
    TypeTransaction,
    CategorieTransaction
)


class GestionTresorerie:

    def enregistrer_reglement(
        self,
        facture: Facture,
        compte: CompteBancaire,
        montant,
        date_operation: date
    ):
        # 1. Vérifier les objets reçus
        if not isinstance(facture, Facture):
            raise TypeError("Une facture valide est nécessaire.")

        if not isinstance(compte, CompteBancaire):
            raise TypeError("Un compte bancaire valide est nécessaire.")

        # 2. Vérifier et convertir le montant
        try:
            montant = Decimal(str(montant))
        except (InvalidOperation, ValueError):
            raise ValueError("Le montant du règlement est invalide.")

        if not montant.is_finite() or montant <= 0:
            raise ValueError("Le règlement doit être positif et fini.")

        if montant > facture.reste_a_payer:
            raise ValueError(
                "Le règlement dépasse le reste à payer."
            )

        if not isinstance(date_operation, date):
            raise ValueError("La date de règlement est invalide.")

        # 3. Déterminer le sens du mouvement bancaire
        if facture.type_facture == TypeFacture.CLIENT:
            type_transaction = TypeTransaction.RECETTE
            categorie = CategorieTransaction.VENTE

        elif facture.type_facture == TypeFacture.FOURNISSEUR:
            type_transaction = TypeTransaction.DEPENSE
            categorie = CategorieTransaction.FOURNISSEUR

        else:
            raise ValueError("Type de facture non reconnu.")

        # 4. Créer la transaction bancaire
        transaction = Transaction(
            montant=montant,
            type_transaction=type_transaction,
            date_operation=date_operation,
            categorie=categorie,
            description=(
                f"Règlement facture {facture.numero} - {facture.tiers}"
            )
        )

        # 5. Mettre à jour la facture et le compte
        facture.enregistrer_paiement(montant)
        compte.ajouter_transaction(transaction)

        return transaction
