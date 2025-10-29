# 🚀 Guide d'utilisation - Plateforme de traduction AMI

## Sommaire

- [Qu'est-ce que cette plateforme ?](#quest-ce-que-cette-plateforme-)
- [Comment utiliser la plateforme](#-comment-utiliser-la-plateforme)
- [Configuration avancée](#-configuration-avancée)
  - [Training Book](#training-book)
  - [Packshots (Images produits)](#packshots-images-produits)
  - [Configuration des langues et glossaire](#configuration-des-langues-et-glossaire)
- [Types de fichiers supportés](#-types-de-fichiers-supportés)
- [Langues disponibles](#-langues-disponibles)
- [Temps de traitement](#-temps-de-traitement)
- [Résolution de problèmes](#-résolution-de-problèmes)
- [Conseils d'utilisation](#-conseils-dutilisation)
- [Utilisation du Training Book](#-utilisation-du-training-book)
- [Règles initiales de traduction par langue](#-règles-initiales-de-traduction-par-langue)

---

## Qu'est-ce que cette plateforme ?

Cette application vous permet de :
- **Traduire automatiquement** vos fichiers Excel dans plusieurs langues
- **Générer des descriptions** de produits à partir de vos données
- **Suivre l'avancement** de vos tâches en temps réel
- **Télécharger** les résultats traités

---

## 🎯 Comment utiliser la plateforme

### Étape 1 : Accéder à l'application
1. Ouvrez votre navigateur web
2. Allez à l'adresse : `http://localhost:3000` ou `https://origami-dev.amiparis.com/`
3. Connectez-vous avec le mot de passe fourni par votre équipe technique (voir `README-TECH.md`)

### Étape 2 : Uploader votre fichier
1. Cliquez sur **"Choisir le fichier"**
2. Sélectionnez votre fichier Excel (.xlsx)
3. Attendez que le fichier soit uploadé

Vous pouvez uploader un fichier test contenant seulement une ligne pour vérifier le bon fonctionnement de l'outil.

### Étape 3 : Choisir votre action
**Pour traduire :**
- Cliquez sur **"Traduire"**
- Suivez la progression en temps réel grâce à la barre de progression

**Pour générer des descriptions :**
- Cliquez sur **"Générer description"**
- Suivez la progression en temps réel grâce à la barre de progression

### Étape 4 : Récupérer vos résultats
1. Une fois terminé, les fichiers de sortie apparaitront dans la section à droite **"Fichiers disponibles"**
2. Cliquez sur le bouton pour télécharger votre fichier traité
3. Ouvrez-le avec Excel pour voir les résultats

### Fichiers de sortie

La plateforme génère plusieurs types de fichiers de sortie selon l'action choisie :

#### 📄 **Fichiers de traduction**

1. **Fichier principal traduit** (ex: `translation_main_{nom donné}.xlsx`)
   - Contient toutes vos données originales avec les colonnes traduites ajoutées
   - Format : Une nouvelle colonne pour chaque langue traduite
   - Exemple : `nom_FR` → `nom_DE`, `nom_JP`, `nom_KR`, etc.

2. **Résultats détaillés de traduction** (ex: `translation_main_{nom donné}_details_results.xlsx`)
   - Fichier d'analyse approfondie avec les erreurs potentielles, les scores de qualité quand une référence existe, et les termes du glossaire utilisés.
   - **Colonnes détaillées** :
     - `article_code` : Code/référence du produit
     - `row_index` : Numéro de ligne dans le fichier original excel
     - `target_column` : Colonne traduite (ex: nom, description)
     - `target_language` : Langue cible de la traduction
     - `source_french` : Texte source en français
     - `source_english` : Texte source en anglais
     - `reference_translation` : Traduction de référence (si disponible)
     - `model_translation` : Traduction générée par le modèle
     - `used_glossary_terms` : Termes du glossaire utilisés dans cette traduction
     - `status` : Statut de la traduction (success, error, warning)
     - `error_message` : Message d'erreur éventuel
     - `prompt_tokens` : Nombre de tokens dans le prompt
     - `completion_tokens` : Nombre de tokens générés
     - `total_tokens` : Total des tokens utilisés
     - `bleu_score` : Score BLEU (qualité de traduction, 0-100)
     - `chrf_score` : Score ChrF (qualité au niveau caractères, 0-100)
     - `bert_score` : Score BERT (similarité sémantique, 0-1) 
     - `has_reference` : Indique si une traduction de référence était disponible

#### 📝 **Fichiers de génération de descriptions**

1. **Fichier principal avec descriptions** (ex: `description_main_{nom donné}.xlsx`)
   - Contient vos données originales avec les nouvelles descriptions générées
   - Format : Nouvelles colonnes de descriptions pour chaque langue

#### **Fichier combiné**

Le fichier combiné regroupe à la fois toutes les traductions et les descriptions générées pour vos produits.  
Il présente les nouvelles descriptions générées en priorité, suivies des descriptions existantes, afin de faciliter la comparaison et la validation.

> **Remarque :**  
> Ce fichier n'est disponible au téléchargement **qu'après avoir effectué à la fois une traduction et une génération de descriptions** sur votre fichier
#### ⚠️ **Important**
- Testez d'abord avec un fichier avec 1 ou 2 lignes pour s'assurer que tout fonctionne.
- Les fichiers de sortie sont automatiquement supprimés après **24 heures**
- Téléchargez immédiatement vos résultats après traitement

---
## ⚙️ Configuration avancée

### Accéder aux paramètres
1. Sur la page principale, cliquez sur le bouton **"Configuration"** (icône d'engrenage)
2. Vous accédez alors aux options de configuration avancée

### Training Book
Le training book permet d'améliorer la qualité des générations en fournissant des exemples :

1. Dans l'onglet **"Training Book"** :
   - Cliquez sur **"Choisir le fichier"** pour uploader votre document PDF
   - Ce document servira de référence pour générer des descriptions de meilleure qualité en donnant du contexte sur la collection
   - Le système analysera automatiquement le contenu pour améliorer ses réponses
   - Donnez le nom de la collection (ex. fw25)
   (Pour comprendre l'utilisation du training book dans la génération de descriptions, référez vous à la partie [Utilisation du Training Book](#-utilisation-du-training-book)  )

2. **Gestion du cache contextuel** :
   - Visualisez les collections de contexte existantes
   - Supprimez les anciens caches si nécessaire
   - Le cache améliore les performances en conservant les analyses précédentes

### Packshots (Images produits)
Ajoutez des images produits pour enrichir vos descriptions :

1. Dans l'onglet **"Packshots"** :
   - **Upload** : Glissez-déposez vos images ou cliquez pour les sélectionner
   - **Formats supportés** : JPG, PNG
   - Les images sont associées automatiquement aux produits par nom de fichier (le sku)

2. **Gestion des packshots** :
   - Recherchez des images par nom (par sku)


### Configuration des langues et glossaire
Personnalisez les traductions selon vos besoins spécifiques :

1. Dans l'onglet **"Langues"** :
   
   **Règles de traduction** :
   - Sélectionnez une langue dans la liste de gauche
   - Modifiez les règles de traduction spécifiques à cette langue
   - Exemple : "Utiliser un ton formel" ou "Éviter les anglicismes"
   - Cliquez sur **"Sauvegarder les règles"**

   > **Attention !** Cette action est irréversible ! Pour revenir aux règles initiales, vous pouvez les copier/coller depuis la section [📝 Règles initiales de traduction par langue](#-règles-initiales-de-traduction-par-langue)

   **Gestion du glossaire** :
   - Filtrez par catégorie (boutons "Toutes", catégories spécifiques)
   - **Ajouter des termes** : Définissez comment traduire des mots techniques
   - **Approuver/Rejeter** : Validez les suggestions automatiques du système
   - Le glossaire assure la cohérence terminologique dans toutes vos traductions

2. **Bonnes pratiques** :
   - Définissez vos termes métier avant de lancer de gros volumes
   - Utilisez des règles claires et précises pour chaque langue
   - Validez régulièrement les nouveaux termes proposés par le système

---

## 📋 Types de fichiers supportés

- **Excel** (.xlsx) avec vos données produits

---

## 🌍 Langues

- **Français et Anglais** → Allemand, Espagnol, Italien, Japonais, Koréen


---

## ⏱️ Temps de traitement

- **Traduction** : 3 minutes pour 10 produits en 5 langues (35 traductions pour chaque produit)- soit *6h30 pour une collection de 1200 produits*
- **Génération de descriptions** : 3 minutes pour 10 produits en 7 langues - soit *6h30 pour une collection de 1200 produits*

---

## ❓ Résolution de problèmes


### Mon fichier ne s'upload pas
- Vérifiez que c'est un fichier .xlsx
- Essayez avec un autre navigateur

### La traduction prend trop de temps
- Les gros fichiers peuvent prendre plus de temps
- Vous pouvez fermer la page et revenir plus tard
- Vos données sont sauvegardées automatiquement

### Mes termes de glossaire ne sont pas appliqués
- Vérifiez que vous avez bien sauvegardé les règles de langue
- Assurez-vous que les termes sont approuvés (pas en attente)
- Relancez la traduction après avoir mis à jour le glossaire

### Le training book ne semble pas avoir d'effet
- Vérifiez que le fichier PDF est bien uploadé et analysé
- Attendez quelques minutes après l'upload pour l'analyse
- Assurez-vous que le contenu du training book est pertinent pour vos produits



---

## 💡 Conseils d'utilisation

✅ **Sauvegardez vos fichiers originaux** avant traitement

✅ **Sauvegardez les fichiers de sortie** car ils seront automatiquement nettoyés au bout de 24 heures

✅ **Configurez votre glossaire** avant de traiter de gros volumes pour assurer la cohérence

✅ **Uploadez un training book** pour améliorer la qualité des descriptions générées

✅ **Ajoutez des packshots** pour enrichir vos descriptions avec des références visuelles

✅ **Définissez des règles de traduction** spécifiques à chaque langue selon vos besoins métier

---


### 📚 Utilisation du Training Book

Le **Training Book** est un document PDF que vous pouvez uploader pour chaque collection afin d'améliorer la qualité et la pertinence des descriptions générées par la plateforme.

1. **Upload du Training Book**
   - Rendez-vous dans l'onglet **"Training Book"** de la page de configuration.
   - Sélectionnez et uploadez un fichier PDF correspondant à la collection souhaitée.
   - Renseignez le nom de la collection correspondante (ex: fw25, ss25...)
   - Le système analyse automatiquement le contenu du PDF après l'upload.

2. **Extraction et découpage du contexte**
   - Le texte du Training Book est extrait et divisé en deux types de contexte :
     - **Contexte statique** : informations générales sur la collection (esprit, inspiration, palette, ADN, etc.).
     - **Contexte dynamique** : informations spécifiques sur les produits (focus pièces, storytelling produit...).
   - Le contexte dynamique est ensuite découpé ("chunké") en sections plus petites pour faciliter la recherche d'informations pertinentes lors de la génération.

3. **Utilisation lors de la génération de descriptions**
   - Lorsqu'une description de produit est générée, le modèle tente d'identifier la collection du produit (dans la colonne `categories` de l'excel).
   - Si un Training Book est disponible pour cette collection :
     - Le **contexte statique** de la collection est injecté dans le prompt pour donner une vision globale et cohérente.
     - Seules les parties pertinentes du **contexte dynamique** (celles qui concernent le produit ou sa catégorie) sont également ajoutées au prompt.
   - Cela permet d’obtenir des descriptions plus précises, fidèles à l’esprit de la collection et enrichies d’informations techniques ou narratives issues du Training Book.

---

## 📝 Règles initiales de traduction par langue

**Allemand (DE):**  
We will use the “vouvoiement” form of address in translations, and inclusive writing will not be applied.
As in English, collection names will be kept in French (e.g. Ami de Coeur, Accordéon).
Product names will be constructed as follows: Collection name + Piece (ex: Ami de Coeur Cardigan, Accordéon Clutch).
Colors will be handled as follows: the “classic” colors (red, blue, yellow, etc.) will be translated into German, and the rest of the colors will remain in English.

**Espagnol (ES):**  
We will use the “vouvoiement” form of address in translations, and inclusive writing will not be applied.
As in English, collection names will be kept in French (e.g. Ami de Coeur, Accordéon, Paris Paris, Marcel, etc).
Product names will be constructed the same way it is in French.

**Italien (IT):**  
We will use the “vouvoiement” form of address in translations, and inclusive writing will not be applied.
As in English, collection names will be kept in French (e.g. Ami de Coeur, Accordéon, Paris Paris, Marcel, etc).
Product names will be constructed the same way it is in French.


**Japonais (JP):**  
We will use the “vouvoiement” form of address in translations, and inclusive writing will not be applied.
As in English, collection names will be kept in French (e.g. Ami de Coeur, Accordéon, Paris Paris, Marcel, etc).
The AMI dedicated team in Japan worked on a glossary accessible in separate file. 


**Coréen (KR):**  
We will use the “vouvoiement” form of address in translations, and inclusive writing will not be applied.
All the collection names will be transalted in Korean (e.g. Ami de Coeur, Accordéon, Paris Paris, Marcel, etc).

---

**Bonne utilisation de la plateforme ! 🎉**