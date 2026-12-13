# Käyttöoikeuspyyntöportaali (Power Platform + Azure)

Yksinkertainen käyttöoikeuspyyntöportaali, joka on toteutettu **Microsoft Power Platformilla** ja **Microsoft Azurella**. Käyttäjä tekee käyttöoikeuspyynnön Power Apps -lomakkeella, Power Automate hoitaa hyväksyntälogiikan ja Pythonilla toteutettu Azure Function tallentaa lokimerkinnän Azure Table Storageen.

## Miten järjestelmä toimii

1. **Power Apps (Käyttöliittymä):**
   Käyttäjä syöttää nimensä, kohdejärjestelmän (esim. Azure DevOps), haettavan roolin (`Reader` tai `Admin`) sekä perustelun pyynnölle. Lomake estää tyhjän pyynnön lähettämisen ennen kuin pakolliset kentät on täytetty.

   ![Tyhjä lomake ja syötteiden tarkistus](images/power_apps_2.png)
   ![Täytetty käyttöoikeuspyyntö](images/power_apps_1.png)

2. **Power Automate (Työnkulku ja hyväksyntä):**
   * **Reader-rooli:** Hyväksytään automaattisesti ja lähetetään suoraan Azure Functionille.
   * **Admin-rooli:** Lähettää ensin hyväksyntäpyynnön. Jos pyyntö hyväksytään, tiedot lähetetään Azure Functionille.
   * **Ilmoitukset:** Lähettää käyttäjälle sähköpostin, kun pyyntö on hyväksytty tai hylätty.
   * **Virheenkäsittely (`Try / Catch`):** Varsinainen suoritus on paketoitu `Try`-lohkon sisälle. Jos HTTP-kutsu tai jokin toiminto epäonnistuu, `Catch`-lohko ottaa virheen kiinni ja lähettää hälytyssähköpostin pyynnön tiedoilla.

   ![Power Automate -työnkulku](images/power_automate.png)

3. **Azure Function & Table Storage (Taustajärjestelmä):**
   * **Pythonilla** toteutettu HTTP-pohjainen Azure Function vastaanottaa tiedot Power Automatelta ja tallentaa niistä lokimerkinnän **Azure Table Storageen**.
   * Yhdistää Azure Storageen **Managed Identity** -tunnistautumisella ilman koodiin tallennettuja salasanoja tai yhteysmerkkijonoja.

   ![Azure Table Storage -lokimerkintä](images/table_storage.png)

## Projektin rakenne

* `function_app.py` – Python Azure Functionin lähdekoodi
* `host.json` & `requirements.txt` – Azure Functionin asetukset ja Python-riippuvuudet
* `solution/AccessRequestPortal_1_0_0_1.zip` – Viety Power Platform -ratkaisupaketti (sisältää Canvas App -sovelluksen ja Power Automate -työnkulun)
* `images/` – Projektin kuvakaappaukset
* `README.md` – Projektin dokumentaatio

## Power Platform -ratkaisun tuonti omaan ympäristöön

1. Avaa [make.powerapps.com](https://make.powerapps.com) ja siirry kohtaan **Solutions**.
2. Valitse **Import solution** ja lataa tiedosto `solution/AccessRequestPortal_1_0_0_1.zip`.
3. Yhdistä **Office 365 Outlook**- ja **Approvals**-yhteydet, kun tuontitoiminto pyytää niitä.
4. Avaa `Process Access Request` -työnkulku ja päivitä HTTP-toimintojen osoitteet osoittamaan omaan Azure Function -päätepisteeseesi.