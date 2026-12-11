# LabOnDemand

LabOnDemand est un orchestrateur de laboratoires automatique.

## À propos du projet

LabOnDemand est conçu pour être déployé sur serveur, sur système Linux avec GNS3 afin de déployer des VMs.
Le projet comprend :

- Un serveur linux contenant un serveur GNS3 vierge.
- Un frontend permettant la gestion automatique des maquettes
- Une API REST FASTAPI en Python permettant le lien entre GNS3 et notre frontend.

## Fonctionnalités

- Déploiement d'agents locaux sur Windows et Linux
- Détection des vulnérabilités OS et applicatives
- Remontée des informations vers un agent web centralisé
- Comparaison des versions logicielles avec les CVE connues
- Mise à disposition de l'encycloépdie des CVE avec la BDD du NIST

## Technologies utilisés

- Ansible : https://docs.ansible.com/
- Docker & docker compose : https://docs.docker.com/
- Python 3.13 : https://hub.docker.com/layers/library/python/3.13-slim/images/sha256-9807f7bb8a4c85e2cdbdd5b6823b3640a6ccef021d0e7b7daadb4142597fbbc3
- NodeJS 24.22.3 & React : https://hub.docker.com/_/node
- MariaDB : https://hub.docker.com/_/mariadb

## Installation

### Prérequis

Pour faire tourner le projet le prérequis est un serveur GNS3 (VM ou Serveur). Vous pouvez créer une seconde VM pour ce repo, mais tout est faisable sur une seule machine (la mise en prod est faites sur un seul serveur)

### Front

```bash
docker compose up front --build -d
```

### API

```bash
docker compose up api --build -d
```

### Mariadb

```bash
docker compose up db --build -d
```

## Utilisation

Le nom de domaine et l'adresse IP ont été tous deux choisit avec le service ITmétier d'Orange Cyberdéfense, le serveur est installé dans une baie dans les locaux. L'utilisation du projet se fait depuis le front WEB disponible depuis

## Roadmap 2026 - 2027

### Création, récupération et paramétrage des images propres
- [X] Récupération QCOW2 pour 5 principaux constructeurs (Fortinet, Checkpoint, Palo Alto, Cisco, F5)
- [ ] Récupération QCOW2 globale
- [X] Paramétrage simple et manuel des appliances
- [ ] Récupération des appliances pré-paramétrés
- [ ] Gestion des licences

### Fonction principales de gestion GNS3
- [X] Création d'une appliance / Réseau
- [X] Suppression d'une appliance / Réseau
- [X] Link entre deux appliances / Réseaux
- [X] Unlink entre deux appliances / Réseaux

- [X] Création d'une appliance / Réseau
- [X] Suppression d'une appliance / Réseau
- [X] Link entre deux appliances / Réseaux
- [X] Unlink entre deux appliances / Réseaux

### Automatisation

- [ ] Récupération des données principales
- [ ] Récupération des données disques (fichier de configurations, récupération des applications)
- [ ] Injection des données principales
- [ ] Injection des données disques (fichier de configurations, récupération des applications)
- [ ] Suppression et sauvegarde automatique d'une maquette
- [ ] Re-création depuis une sauvegarde d'une maquette complette
- [ ] Création d'une maquette complète depuis un fichier JSON explicatif

### IA

- [ ] Image -> JSON
- [ ] Prompt -> JSON
- [ ] Formulaire -> JSON

### Paramétrage et hardening du serveur

- [ ] Installation GNS3
- [ ] Link du serveur au NAS syno2 entreprise
- [ ] Hardening général

### Cahier des charges 
- [ ] Gestion de projet
- [ ] Description des fonctionnalités

Le cahier des charges est voué à évoluer lors de la conception du projet, le besoin peut évoluer.

## Contributeurs

- LEFEVRE Kyllian
- Orange Cyberdéfense

## Contact

Pour toute question ou suggestion, n'hésitez pas à nous contacter :

- k.lefevre@myskolae.fr

### Docs

- Commits : https://www.conventionalcommits.org/en/v1.0.0/
- Ansible : https://docs.ansible.com/
- GNS3 : https://gns3-server.readthedocs.io/en/stable/
- i18next : https://www.i18next.com/
- i18next dom : https://react.i18next.com/latest/withtranslation-hoc
- Collègues de travail STAM et Support OCD concernant la mise en place et les premiers paramétrages des applianc

# LabOnDemand

LabOnDemand est un orchestrateur de laboratoires automatique.

## À propos du projet

LabOnDemand est conçu pour être déployé sur serveur, sur système Linux avec GNS3 afin de déployer des VMs.
Le projet comprend :

- Un serveur linux contenant un serveur GNS3 vierge.
- Un frontend permettant la gestion automatique des maquettes
- Une API REST FASTAPI en Python permettant le lien entre GNS3 et notre frontend.

## Fonctionnalités

- Déploiement d'agents locaux sur Windows et Linux
- Détection des vulnérabilités OS et applicatives
- Remontée des informations vers un agent web centralisé
- Comparaison des versions logicielles avec les CVE connues
- Mise à disposition de l'encycloépdie des CVE avec la BDD du NIST

## Technologies utilisés

- Ansible : https://docs.ansible.com/
- Docker & docker compose : https://docs.docker.com/
- Python 3.13 : https://hub.docker.com/layers/library/python/3.13-slim/images/sha256-9807f7bb8a4c85e2cdbdd5b6823b3640a6ccef021d0e7b7daadb4142597fbbc3
- NodeJS 24.22.3 & React : https://hub.docker.com/_/node
- MariaDB : https://hub.docker.com/_/mariadb

## Installation

### Prérequis

Pour faire tourner le projet le prérequis est un serveur GNS3 (VM ou Serveur). Vous pouvez créer une seconde VM pour ce repo, mais tout est faisable sur une seule machine (la mise en prod est faites sur un seul serveur)

### Front

```bash
docker compose up front --build -d
```

### API

```bash
docker compose up api --build -d
```

### Mariadb

```bash
docker compose up db --build -d
```

## Utilisation

Le nom de domaine et l'adresse IP ont été tous deux choisit avec le service ITmétier d'Orange Cyberdéfense, le serveur est installé dans une baie dans les locaux. L'utilisation du projet se fait depuis le front WEB disponible depuis

## Roadmap 2026 - 2027

### Création, récupération et paramétrage des images propres

- [ ] Récupération QCOW2 pour 5 principaux constructeurs (Fortinet, Checkpoint, Palo Alto, Cisco, F5)
- [ ] Récupération QCOW2 globale
- [ ] Paramétrage simple et manuel des appliances
- [ ] Récupération des appliances pré-paramétrés
- [ ] Gestion des licences

### Fonction principales de gestion GNS3

- [ ] Création d'une appliance / Réseau
- [ ] Suppression d'une appliance / Réseau
- [ ] Link entre deux appliances / Réseaux
- [ ] Unlink entre deux appliances / Réseaux

### Automatisation

- [ ] Récupération des données principales
- [ ] Récupération des données disques (fichier de configurations, récupération des applications)
- [ ] Injection des données principales
- [ ] Injection des données disques (fichier de configurations, récupération des applications)
- [ ] Suppression et sauvegarde automatique d'une maquette
- [ ] Re-création depuis une sauvegarde d'une maquette complette
- [ ] Création d'une maquette complète depuis un fichier JSON explicatif

### IA

- [ ] Image -> JSON
- [ ] Prompt -> JSON
- [ ] Formulaire -> JSON

### Paramétrage et hardening du serveur

- [ ] Installation GNS3
- [ ] Link du serveur au NAS syno2 entreprise
- [ ] Hardening général

- [X] MEP infra de plusieurs machines (Wserver, linux.s, window.s, dont distributions sensibles)
- [X] Télécharger des APP professionnelles, dont versions vulnérables

### Cahier des charges

- [ ] Gestion de projet
- [ ] Description des fonctionnalités

Le cahier des charges est voué à évoluer lors de la conception du projet, le besoin peut évoluer.

## Contributeurs

- LEFEVRE Kyllian
- Orange Cyberdéfense

## Contact

Pour toute question ou suggestion, n'hésitez pas à nous contacter :

- k.lefevre@myskolae.fr

### Docs

- Commits : https://www.conventionalcommits.org/en/v1.0.0/
- Ansible : https://docs.ansible.com/
- GNS3 : https://gns3-server.readthedocs.io/en/stable/
- i18next : https://www.i18next.com/
- i18next dom : https://react.i18next.com/latest/withtranslation-hoc
- Collègues de travail STAM et Support OCD concernant la mise en place et les premiers paramétrages des appliances
