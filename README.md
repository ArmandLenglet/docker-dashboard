# 🗺️ docker-dashboard

Dashboard web interne affichant une **carte des applicatifs** Docker en cours sur une VM, avec liens directs et **mise à jour automatique** dès qu'un container est lancé, arrêté ou supprimé.

## État du projet

- [x] Maquette web interactive (`preview/dashboard-preview.html`)
- [ ] Backend (Flask + événements Docker via SSE)
- [ ] Dockerfile + docker-compose
- [ ] Déploiement sur la VM

## Fonctionnement prévu

1. Un seul container `dashboard` monte le socket Docker en **lecture seule** (`/var/run/docker.sock:ro`).
2. Il écoute les événements Docker (start / stop / die / destroy) et les pousse au navigateur (SSE).
3. Les liens sont générés à partir des ports publiés : `http://<IP-VM>:<port>`.
4. Les ports de bases de données connus (5432, 3306, 6379, 27017...) s'affichent sans bouton « Ouvrir ».

## Personnalisation par labels Docker

| Label | Effet |
|---|---|
| `dashboard.name=Mon App` | Nom affiché |
| `dashboard.url=https://app.interne.lan` | URL personnalisée |
| `dashboard.icon=📊` | Icône de la carte |
| `dashboard.hide=true` | Masque le container |

## Aperçu

Ouvrir `preview/dashboard-preview.html` dans un navigateur (données fictives, bouton « Simuler un nouveau container »).

## Licence

MIT
