SmartCash — Application de Gestion et d'Analyse de Trésorerie

SmartCash est une application console développée en Python selon les principes de la Programmation Orientée Objet (POO) et de l'architecture modulaire. Elle permet de suivre un compte bancaire professionnel, d'enregistrer des mouvements de trésorerie (recettes et dépenses), de gérer les factures clients et fournisseurs, d'analyser les prévisions financières à 30 jours et de sauvegarder l'état des données au format JSON.

Table des matières

Fonctionnalités principales

Architecture du projet

Conception Orientée Objet & Diagramme de classes

Installation et prérequis

Utilisation

Exécution des tests unitaires

Bonnes pratiques et choix techniques

Limites et perspectives d'évolution

Fonctionnalités principales

Gestion du compte bancaire : consultation du solde initial, du solde actuel calculé dynamiquement et de l'historique complet des transactions.

Suivi des transactions : ajout de recettes et de dépenses catégorisées (CategorieTransaction) avec validation stricte des montants (Decimal) et des dates (ISO 8601).

Gestion des factures (clients et fournisseurs) :

création de factures avec contrôle d'unicité du numéro et cohérence des dates d'émission et d'échéance ;

calcul automatique du montant déjà payé, du reste à payer et du statut (EN_ATTENTE, PARTIELLEMENT_PAYEE, PAYEE, EN_RETARD).

Enregistrement des règlements : paiement total ou partiel d'une facture générant automatiquement la transaction correspondante sur le compte bancaire.

Analyse prévisionnelle de trésorerie : calcul des encaissements et décaissements prévus sur un horizon de 30 jours, estimation du solde prévisionnel et détection des factures en retard.

Persistance des données : sauvegarde et restauration automatique de l'état de l'application dans data/smartcash.json.

Architecture du projet

Le projet respecte le principe de séparation des responsabilités (SRP — Single Responsibility Principle) :

SmartCash/
├── data/
│   └── smartcash.json                 # Fichier de sauvegarde des données
├── models/                            # Objets métier et règles de validation
│   ├── __init__.py
│   ├── compte_bancaire.py             # Modèle CompteBancaire et calcul du solde
│   ├── facture.py                     # Modèle Facture, TypeFacture et statuts
│   └── transaction.py                 # Modèle Transaction, TypeTransaction et catégories
├── services/                          # Logique applicative et persistance
│   ├── __init__.py
│   ├── analyse_tresorerie.py          # Génération de rapports et prévisions à 30 jours
│   ├── gestion_tresorerie.py          # Coordination des règlements entre Facture et CompteBancaire
│   └── persistance_json.py            # Sérialisation et désérialisation JSON
├── tests/                             # Suite de tests unitaires (unittest)
│   ├── test_analyse_tresorerie.py
│   ├── test_compte_bancaire.py
│   ├── test_facture.py
│   ├── test_gestion_tresorerie.py
│   ├── test_persistance_json.py
│   └── test_transaction.py
├── docs/
│   ├── CONCEPTION.md
│   └── DIAGRAMME_UML.md
├── main.py                            # Point d'entrée et interface console interactive
├── README.md                          # Documentation du projet
└── requirements.txt                   # Dépendances du projet


Conception Orientée Objet & Diagramme de classes

models/ (Domaine métier) : encapsule les données et garantit l'intégrité des invariants (ex. : refus d'un montant négatif, contrôle du reste à payer d'une facture, calcul du solde à partir des transactions).

services/ (Couche service) : orchestre les opérations transverses sans polluer les entités métier (paiement d'une facture impactant un compte, calcul d'indicateurs financiers, lecture/écriture disque).

main.py (Interface utilisateur) : gère uniquement les interactions clavier/écran et délègue l'ensemble des traitements aux modèles et services.

classDiagram
    class CompteBancaire {
        +str numero
        +str nom
        +Decimal solde_initial
        +list~Transaction~ transactions
        +Decimal solde
        +ajouter_transaction(transaction)
    }

    class Transaction {
        +Decimal montant
        +TypeTransaction type_transaction
        +date date_operation
        +CategorieTransaction categorie
        +str description
    }

    class Facture {
        +str numero
        +TypeFacture type_facture
        +str tiers
        +Decimal montant
        +Decimal montant_paye
        +date date_emission
        +date date_echeance
        +str description
        +Decimal reste_a_payer
        +enregistrer_paiement(montant)
        +obtenir_statut(date_reference)
    }

    class GestionTresorerie {
        +enregistrer_reglement(facture, compte, montant, date_reglement)
    }

    class AnalyseTresorerie {
        +generer_rapport(compte, factures, date_reference, horizon_jours)
    }

    class PersistanceJSON {
        +sauvegarder(compte, factures, chemin)
        +charger(chemin)
    }

    CompteBancaire "1" o-- "*" Transaction : contient
    GestionTresorerie ..> Facture : met à jour
    GestionTresorerie ..> CompteBancaire : crédite / débite
    AnalyseTresorerie ..> CompteBancaire : analyse
    AnalyseTresorerie ..> Facture : évalue
    PersistanceJSON ..> CompteBancaire : sérialise
    PersistanceJSON ..> Facture : sérialise


Installation et prérequis

Python 3.10+ (testé sous Python 3.12)

Aucune bibliothèque externe lourde requise (utilisation des modules standards decimal, datetime, pathlib, json, enum, unittest).

1. Cloner ou ouvrir le dossier du projet

cd SmartCash


2. Créer et activer un environnement virtuel (recommandé)

Sous Windows (PowerShell) :

python -m venv venv
.\venv\Scripts\Activate.ps1


Sous Linux / macOS :

python3 -m venv venv
source venv/bin/activate


3. Installer les dépendances (si présentes dans requirements.txt)

pip install -r requirements.txt


Utilisation

Lancer l'application depuis la racine du projet :

python main.py


Au premier lancement, si le fichier data/smartcash.json n'existe pas, un compte professionnel initial (001) doté d'un solde de 10 000 € est automatiquement créé.

Menu interactif

=============================================
             SMARTCASH
       GESTION DE TRESORERIE
=============================================
1. Consulter le solde bancaire
2. Ajouter une recette
3. Ajouter une dépense
4. Créer une facture
5. Enregistrer un règlement
6. Consulter les factures
7. Analyser la trésorerie
8. Sauvegarder les données
9. Quitter
=============================================


Exécution des tests unitaires

L'ensemble des classes métier et des services est couvert par des tests unitaires dans le dossier tests/. Pour exécuter toute la suite de tests :

python -m unittest discover -s tests -v


Pour exécuter un module de test spécifique (par exemple Transaction) :

python -m unittest tests.test_transaction -v


Bonnes pratiques et choix techniques

Précision financière (Decimal) : tous les montants monétaires utilisent decimal.Decimal plutôt que float afin d'éviter les erreurs d'arrondi en virgule flottante.

Typage fort via Énumérations (Enum) : TypeTransaction, CategorieTransaction, TypeFacture et les statuts de facture éliminent les chaînes de caractères magiques (magic strings).

Découplage et testabilité : chaque classe métier et chaque service possède son propre fichier de test unitaire dédié, sans dépendance à l'interface console.

Validation défensive : les entrées utilisateurs sont contrôlées dans main.py et les règles métier critiques sont revalidées à l'intérieur des constructeurs et méthodes des modèles.

Limites et perspectives d'évolution

Sauvegarde manuelle : la persistance dans data/smartcash.json s'effectue via l'option 8 ou lors de la sortie (9) ; une sauvegarde automatique après chaque opération critique pourra être ajoutée.

Multi-comptes : l'application gère actuellement un compte professionnel principal ; l'architecture permet d'étendre PersistanceJSON et le menu pour administrer plusieurs comptes bancaires.

Export et visualisation : ajout d'un export CSV/PDF des rapports de trésorerie ou d'une interface graphique/web.