
from decimal import Decimal, InvalidOperation


from models.transaction import Transaction, TypeTransaction


class CompteBancaire:
    """Représente un compte bancaire d'une entreprise."""

    def __init__(self, numero: str, nom: str, solde_initial):
        self._numero = numero.strip()
        self._nom = nom.strip()
        self._solde_initial = self._convertir_montant(solde_initial)
        self._transactions = []

        self._valider_informations()

    @staticmethod
    def _convertir_montant(montant) -> Decimal:
        """Convertit un montant en Decimal et vérifie sa validité."""
        try:
            montant = Decimal(str(montant))
        except (InvalidOperation, ValueError):
            raise ValueError("Le montant doit être numérique.")

        if not montant.is_finite():
            raise ValueError("Le montant doit être un nombre fini.")

        return montant

    def _valider_informations(self):
        """Vérifie les informations du compte."""

        if not self._numero:
            raise ValueError("Le numéro du compte est obligatoire.")

        if not self._nom:
            raise ValueError("Le nom du compte est obligatoire.")

        if self._solde_initial < 0:
            raise ValueError("Le solde initial ne peut pas être négatif.")

    @property
    def numero(self):
        return self._numero

    @property
    def nom(self):
        return self._nom

    @property
    def solde_initial(self):
        return self._solde_initial

    @property
    def transactions(self):
        """Retourne une copie non modifiable de l'historique."""
        return tuple(self._transactions)

    @property
    def solde(self):
        """Retourne le solde actuel du compte."""
        return self.calculer_solde()

    def ajouter_transaction(self, transaction: Transaction):
        """Ajoute une transaction au compte."""

        if not isinstance(transaction, Transaction):
            raise TypeError("Une transaction valide est obligatoire.")

        self._transactions.append(transaction)

    def calculer_solde(self) -> Decimal:
        """Calcule le solde à partir des transactions."""

        total = self._solde_initial

        for transaction in self._transactions:
            total += transaction.obtenir_montant_signe()

        return total

    def afficher_historique(self):
        """Affiche toutes les transactions du compte."""

        if not self._transactions:
            print("Aucune transaction enregistrée.")
            return

        for transaction in self._transactions:
            montant = transaction.obtenir_montant_signe()

            print(
                f"{transaction.date_operation} | "
                f"{transaction.categorie} | "
                f"{montant} EUR | "
                f"{transaction.description}"
            )



    def obtenir_transactions_par_type(self, type_transaction):
        """Filtre les transactions selon leur type."""

        return tuple(
            transaction
            for transaction in self._transactions
            if transaction.type_transaction == type_transaction
        )

    def obtenir_transactions_par_categorie(self, categorie):
        """Filtre les transactions selon leur catégorie."""

        return tuple(
            transaction
            for transaction in self._transactions
            if transaction.categorie == categorie
        )

    def obtenir_transactions_par_periode(self, date_debut, date_fin):
        """Retourne les transactions comprises entre deux dates."""

        if date_debut > date_fin:
            raise ValueError("La date de début doit précéder la date de fin.")

        return tuple(
            transaction
            for transaction in self._transactions
            if date_debut <= transaction.date_operation <= date_fin
        )

    def calculer_total_recettes(self):
        """Calcule le total des recettes."""

        return sum(
            (
                transaction.montant
                for transaction in self._transactions
                if transaction.type_transaction == TypeTransaction.RECETTE
            ),
            Decimal("0")
        )

    def calculer_total_depenses(self):
        """Calcule le total des dépenses."""

        return sum(
            (
                transaction.montant
                for transaction in self._transactions
                if transaction.type_transaction == TypeTransaction.DEPENSE
            ),
            Decimal("0")
        )
