# Tankpreise Chemnitz

Zeichnet rund um die Uhr die Spritpreise aller Tankstellen im Umkreis von Chemnitz auf und zeigt sie als Webseite fürs Handy: deine Favoriten mit aktuellem Preis, den Verlauf, die günstigste Tageszeit und eine Statistik.

- **Daten:** [Tankerkönig-API](https://creativecommons.tankerkoenig.de) (offizielle Daten der Markttransparenzstelle, CC BY 4.0)
- **Aufzeichnung:** GitHub Actions fragt alle ~15 Minuten ab und speichert jede Preisänderung in `data/JJJJ-MM.csv`
- **Webseite:** GitHub Pages, Adresse `https://<dein-github-name>.github.io/<repo-name>/`
- **Kosten:** keine (öffentliches Repository)

Es werden alle Tankstellen im Umkreis aufgezeichnet, nicht nur die Favoriten. Neue Favoriten haben deshalb sofort ihre komplette Historie.

## Einrichtung (ca. 10 Minuten)

### 1. Tankerkönig-API-Key beantragen
Auf https://onboarding.tankerkoenig.de das Formular ausfüllen (Kategorie z. B. „private Webseite“). Der Antrag wird von Hand geprüft, der Key kommt per Mail.

### 2. Repository anlegen
1. Auf https://github.com anmelden (oder kostenlos registrieren).
2. Oben rechts **+ → New repository**, Name z. B. `tankpreise`, Sichtbarkeit **Public**, Haken bei „Add a README file“ → **Create repository**.

### 3. Dateien hochladen
**Einfachster Weg:** GitHub in Claude verbinden (Einstellungen → Connectors → GitHub) und Claude den Repo-Namen sagen. Claude lädt dann alles hoch.

**Von Hand:**
1. Im Repository **Add file → Upload files**, dann `index.html`, `config.json`, `README.md` und den Ordner `scripts` hineinziehen → **Commit changes**.
2. Der Workflow liegt in einem versteckten Ordner und geht beim Hochladen oft verloren. Deshalb: **Add file → Create new file**, als Dateiname `.github/workflows/tankpreise.yml` eintippen, den Inhalt der gleichnamigen Datei aus diesem Paket einfügen → **Commit changes**.

### 4. API-Key als Secret hinterlegen
**Settings → Secrets and variables → Actions → New repository secret**
- Name: `TK_API_KEY`
- Secret: dein Key aus der Mail

### 5. Webseite einschalten
**Settings → Pages → Build and deployment → Source: GitHub Actions**

### 6. Ersten Lauf starten
**Actions → Tankpreise aufzeichnen → Run workflow**. Nach 1–2 Minuten ist die Seite unter `https://<dein-github-name>.github.io/<repo-name>/` erreichbar. Ab dann läuft alles alle 15 Minuten von selbst.

Tipp fürs Handy: Seite im Browser öffnen → Teilen → „Zum Home-Bildschirm“.

## Anpassen

In `config.json`:

| Feld | Bedeutung |
|---|---|
| `lat`, `lng` | Mittelpunkt des Suchkreises (Standard: Chemnitz Zentrum) |
| `radius_km` | Umkreis in km, höchstens 25 |
| `fuel` | Standard-Sorte der Webseite: `e10`, `e5` oder `diesel` |
| `favorites` | IDs deiner Favoriten für alle Geräte (die Webseite zeigt dir die fertige Zeile unter „Favoriten auf allen Geräten gleich haben“) |

Ohne eingetragene Favoriten schlägt die Seite die fünf im Schnitt günstigsten Tankstellen der letzten 7 Tage vor. Mit dem Stern wählst du selbst aus; das wird im jeweiligen Browser gespeichert.

## Gut zu wissen

- Abgefragt wird etwa alle 15 Minuten (GitHub startet geplante Läufe manchmal etwas später). Preisänderungen, die kürzer dauern, können fehlen.
- Die Daten liegen öffentlich im Repository und auf der Webseite. Es sind dieselben Preise, die an jeder Tankstelle aushängen.
- Speicherbedarf: ungefähr 1–2 MB pro Monat.
- Läuft etwas nicht, zeigt die Seite oben einen Hinweis. Unter **Actions** siehst du jeden Lauf mit Meldung (z. B. „Kein API-Key hinterlegt“).
- Bitte nicht häufiger als alle 5 Minuten abfragen, sonst sperrt Tankerkönig den Key.

## Dateien

| Pfad | Inhalt |
|---|---|
| `index.html` | die Webseite (ohne Daten zeigt sie Beispieldaten) |
| `scripts/record.py` | Abfrage und Speicherung, nur Python-Standardbibliothek |
| `.github/workflows/tankpreise.yml` | Zeitplan, Speichern, Veröffentlichen |
| `data/JJJJ-MM.csv` | Preisänderungen: `ts` (UTC), `id`, `e5`, `e10`, `diesel`, `open` |
| `data/stations.json` | Name, Marke, Adresse, Entfernung je Tankstelle |
| `data/latest.json` | letzter abgefragter Stand |
