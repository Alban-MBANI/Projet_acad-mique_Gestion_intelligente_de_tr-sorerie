# SmartCash --- Document de conception

## 1. Présentation

SmartCash est une application pédagogique de gestion de trésorerie
développée en Python. Elle propose une interface en ligne de commande
(CLI) destinée à illustrer la gestion d'un compte bancaire, des recettes
et dépenses, des factures clients et fournisseurs, des règlements ainsi
que l'analyse de trésorerie.

Le projet met en pratique la programmation orientée objet (POO), la
séparation des responsabilités, la validation des données, les tests
automatisés et la persistance au format JSON.

> **Périmètre de ce document :** cette conception est établie à partir
> de l'architecture et des interfaces de code utilisées dans le projet
> au cours de son développement. Les détails internes qui ne sont pas
> visibles dans ces interfaces sont signalés comme des choix de
> conception à confirmer avec le code final.

## 2. Objectifs de conception

Les objectifs principaux sont les suivants :

-   représenter les éléments métier avec des classes dédiées ;
-   séparer les objets métier des services applicatifs ;
-   éviter de mélanger les règles de gestion avec l'affichage du menu ;
-   valider les montants, les dates et les types de données ;
-   enregistrer et restaurer les informations de l'application ;
-   rendre le code testable et facile à faire évoluer.

## 3. Choix techniques

  -----------------------------------------------------------------------
  Choix                               Justification
  ----------------------------------- -----------------------------------
  Python                              Langage principal du projet, adapté
                                      à une application pédagogique
                                      orientée objet.

  Programmation orientée objet        Représenter les concepts métier par
                                      des classes et leurs comportements.

  `Decimal`                           Effectuer les calculs monétaires
                                      sans utiliser les imprécisions
                                      binaires habituelles de `float`.

  `date`                              Représenter les dates d'opération,
                                      d'émission et d'échéance.

  `Enum`                              Encadrer les valeurs possibles des
                                      types de transaction, catégories et
                                      types de facture.

  JSON                                Stocker les données dans un format
                                      textuel simple à consulter et à
                                      transporter.

  `pathlib.Path`                      Manipuler les chemins de fichiers
                                      de manière lisible.

  `unittest`                          Automatiser les vérifications des
                                      classes et services.

  Interface CLI                       Garder une interface simple, sans
                                      dépendance à un framework
                                      graphique.
  -----------------------------------------------------------------------

## 4. Architecture générale

L'application est organisée en quatre zones :

1.  **Point d'entrée (`main.py`)** : affiche le menu, recueille les
    saisies et appelle les fonctionnalités.
2.  **Modèles (`models/`)** : représentent les objets métier et leurs
    règles de validation.
3.  **Services (`services/`)** : coordonnent les opérations, réalisent
    les analyses et gèrent la persistance.
4.  **Tests (`tests/`)** : vérifient le comportement attendu des modèles
    et services.

Le dossier `data/` contient le fichier JSON de sauvegarde utilisé par
l'application.

``` text
SmartCash/
├── main.py
├── models/
│   ├── transaction.py
│   ├── compte_bancaire.py
│   └── facture.py
├── services/
│   ├── gestion_tresorerie.py
│   ├── analyse_tresorerie.py
│   └── persistance_json.py
├── tests/
├── data/
│   └── smartcash.json
├── docs/
│   ├── CONCEPTION.md
│   └── DIAGRAMME_UML.md
└── README.md
```

## 5. Modèles métier

### 5.1. `Transaction`

**Responsabilité :** représenter un mouvement financier individuel.

Les informations utilisées dans le projet sont :

-   `montant` : montant positif de la transaction ;
-   `type_transaction` : recette ou dépense ;
-   `date_operation` : date du mouvement ;
-   `categorie` : catégorie métier ;
-   `description` : libellé explicatif.

Les types et catégories sont représentés par des énumérations (`Enum`).
La méthode `obtenir_montant_signe()` renvoie le montant positif pour une
recette et négatif pour une dépense. Cela permet au compte de calculer
son solde à partir d'une même règle.

### 5.2. `CompteBancaire`

**Responsabilité :** représenter un compte bancaire et conserver son
historique de transactions.

Le compte contient notamment un numéro, un nom, un solde initial et une
collection de transactions. Il expose des propriétés pour consulter ses
informations et des méthodes pour ajouter une transaction, calculer le
solde, afficher l'historique et analyser les mouvements par type,
catégorie ou période.

Le solde courant est calculé à partir du solde initial et des montants
signés des transactions :

`solde = solde_initial + somme des montants signés`

Le compte conserve les transactions et les utilise pour produire ses
totaux de recettes et de dépenses.

### 5.3. `Facture`

**Responsabilité :** représenter une facture émise à un client ou reçue
d'un fournisseur.

Les informations manipulées par l'application comprennent le numéro, le
type de facture, le tiers (client ou fournisseur), le montant, les dates
d'émission et d'échéance, la description et le montant déjà payé.

La facture permet de connaître le montant restant à payer et son statut.
Les règles de validation doivent notamment empêcher un montant négatif
ou un règlement supérieur au reste dû.

Une facture et un mouvement bancaire sont deux notions différentes : la
création d'une facture ne doit pas, à elle seule, modifier le solde
bancaire. C'est l'enregistrement effectif d'un règlement qui produit un
mouvement de trésorerie.

## 6. Services applicatifs

### 6.1. `GestionTresorerie`

**Responsabilité :** coordonner les opérations de règlement entre une
facture et un compte bancaire.

Dans le point d'entrée de l'application, le service est utilisé avec une
opération de la forme :

`enregistrer_reglement(facture, compte, montant, date_reglement)`

Le service doit vérifier que le règlement est valide, mettre à jour le
montant payé de la facture et enregistrer le mouvement correspondant
dans le compte. Le type du mouvement dépend du type de facture : un
règlement client correspond à une recette et un règlement fournisseur à
une dépense.

Cette coordination évite de placer toute la logique de règlement dans le
menu CLI.

### 6.2. `AnalyseTresorerie`

**Responsabilité :** produire un rapport de situation et de prévision de
trésorerie.

Le point d'entrée utilise une opération de la forme :

`generer_rapport(compte, factures, date_reference, horizon_jours)`

Le rapport exploité par le menu contient notamment le solde actuel, les
totaux de recettes et de dépenses, les encaissements et décaissements
prévisionnels, le solde prévisionnel et les factures en retard.

Les prévisions doivent être interprétées comme des estimations fondées
sur les factures et les règles retenues dans l'implémentation ; elles ne
constituent pas une garantie de paiement.

### 6.3. `PersistanceJSON`

**Responsabilité :** enregistrer les objets du domaine et les
reconstruire à partir d'un fichier JSON.

Les interfaces utilisées dans le point d'entrée sont :

-   `sauvegarder(compte, factures, chemin)` ;
-   `charger(chemin)`, qui restitue le compte et la liste des factures.

Le service isole les opérations de lecture et d'écriture du reste de
l'application. Le fichier de données est placé dans
`data/smartcash.json`.

## 7. Relations entre les classes

Les principales relations sont les suivantes :

-   Un `CompteBancaire` contient plusieurs `Transaction`. Il s'agit
    d'une relation de composition dans le modèle métier : les
    transactions constituent l'historique du compte.
-   `GestionTresorerie` utilise un `CompteBancaire` et une `Facture`
    pour enregistrer un règlement.
-   `AnalyseTresorerie` consulte un compte et une collection de factures
    pour produire un rapport.
-   `PersistanceJSON` sérialise et désérialise le compte et les
    factures.
-   `main.py` utilise les modèles et les services, mais ne doit pas
    porter les règles métier complexes.

Le diagramme détaillé est présenté dans `DIAGRAMME_UML.md`.

## 8. Principes de programmation épurée

### 8.1. SRP --- Single Responsibility Principle

Chaque composant possède une responsabilité principale : `Transaction`
représente un mouvement, `CompteBancaire` gère le compte et son
historique, `Facture` représente une créance ou une dette, tandis que
les services coordonnent les opérations, les analyses et la sauvegarde.

### 8.2. DRY --- Don't Repeat Yourself

Les calculs communs et les règles de validation doivent être centralisés
dans des méthodes réutilisables. Par exemple, le calcul du solde est
porté par `CompteBancaire` au lieu d'être recopié dans chaque écran du
menu.

### 8.3. Encapsulation

Les attributs internes du compte sont protégés par convention avec le
préfixe `_`. Des propriétés (`@property`) permettent de contrôler
l'accès aux informations. En Python, ce mécanisme est une convention de
protection et non une confidentialité absolue.

### 8.4. Validation et gestion des erreurs

Les modèles valident les données à leur création ou lors des opérations
métier. Les erreurs attendues sont signalées par des exceptions adaptées
(`ValueError`, `TypeError`, etc.), puis traitées au niveau de
l'interface lorsque cela est pertinent.

### 8.5. Lisibilité et modularité

Les noms de classes et de méthodes décrivent leur rôle. Les modèles, les
services, l'interface et les tests sont répartis dans des modules
distincts.

## 9. Tests

Les tests automatisés sont exécutés avec :

``` powershell
python -m unittest discover -s tests -v
```

Les familles de tests couvrent notamment :

-   les validations et montants signés des transactions ;
-   l'ajout de transactions et le calcul du solde ;
-   la création, le paiement et le statut des factures ;
-   les règlements clients et fournisseurs ;
-   les calculs et prévisions de trésorerie ;
-   la sauvegarde, le chargement et le cas d'un fichier absent.

Chaque test doit vérifier un comportement précis et être nommé de
manière explicite.

## 10. Limites et évolutions possibles

SmartCash est un prototype pédagogique. Les évolutions envisageables
comprennent :

-   la gestion de plusieurs comptes bancaires ;
-   une base de données relationnelle à la place du fichier JSON ;
-   l'export des rapports vers Excel ou PDF ;
-   une interface graphique ou web ;
-   une gestion des utilisateurs et des droits ;
-   des prévisions enrichies par des méthodes statistiques ou de Machine
    Learning ;
-   une journalisation technique et une stratégie de sauvegarde plus
    robuste.

## 11. Conclusion

La conception de SmartCash repose sur la séparation entre les objets
métier, les services applicatifs et l'interface utilisateur. Cette
organisation rend le projet plus lisible, testable et évolutif. Elle
permet également d'illustrer concrètement les notions de POO,
d'encapsulation, de SRP et de DRY dans un cas de gestion de trésorerie.
