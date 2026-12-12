# Azure & Power Platform – Käyttöoikeuspyyntöportaali

Palvelimeton käyttöoikeuspyyntöportaali, joka on toteutettu **Power Appsin**, **Power Automaten**, **Azure Functionsin (Python)** ja **Azure Table Storagen** avulla.

Projektin tavoitteena oli toteuttaa end-to-end-automaatio, jossa käyttöoikeuspyynnöt tarkistetaan roolipohjaisesti, käsitellään tietoturvallisesti ilman koodiin tallennettuja salasanoja ja tallennetaan auditointilokiin.

## Miten sovellus toimii

- **Käyttöliittymä (Power Apps):** Käyttäjä valitsee kohdejärjestelmän, roolin (`Reader` tai `Admin`) ja syöttää perustelun.
- **Hyväksyntälogiikka (Power Automate):** `Reader`-pyynnöt hyväksytään automaattisesti, kun taas `Admin`-pyynnöt vaativat manuaalisen hyväksynnän (Dataverse Approvals). Päätöksestä lähtee sähköpostivahvistus pyytäjälle.
- **Rajapinta ja tietoturva (Azure Functions):** Python-rajapinta validoi pyynnön ja kirjoittaa lokin tietokantaan käyttäen salasanatonta **Managed Identity** -tunnistautumista.
- **Auditointiloki (Azure Table Storage):** Kaikki pyynnöt, päätökset, hyväksyjät ja aikaleimat tallentuvat `AccessRequests`-tauluun.

## Arkkitehtuuri

```mermaid
flowchart TD
    A[Power Apps<br/>Käyttöoikeuspyyntölomake] --> B[Power Automate<br/>Työnkulku]
    B --> C{Haettu rooli?}
    C -->|Reader| D[Automaattinen hyväksyntä]
    C -->|Admin| E[Dataverse Approvals<br/>Manuaalinen hyväksyntä]
    D --> F[HTTP POST -kutsu<br/>API-avain]
    E -->|Hyväksytty / Hylätty| F
    F --> G[Azure Functions Python<br/>Syötteen validointi]
    G -->|Managed Identity| H[(Azure Table Storage<br/>AccessRequests)]
    D --> I[Outlook-sähköposti<br/>Vahvistus pyytäjälle]
    E --> I
```

---

## Kuvakaappaukset

### 1. Power Apps -käyttöliittymä
![Power Apps -käyttöliittymä](images/power_apps.png)

### 2. Power Automate -työnkulku
![Power Automate -työnkulku](images/power_automate.png)

### 3. Azure Table Storage -auditointiloki
![Azure Table Storage](images/table_storage.png)