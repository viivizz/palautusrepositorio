# Koodin katselmointi

Tee perusteellinen katselmointi koko Kivi-paperi-sakset-projektille.

## 1. Työskentelyohjeet

- Katselmoi koko projekti, älä pelkästään viimeisimpiä muutoksia tai git-diffiä.
- Älä rajaa katselmointia viimeisimpään commitiin tai muokattuihin tiedostoihin.
- Muodosta ensin luettelo projektin kaikista lähdekoodi- ja testitiedostoista.
- Käy jokainen luetteloon merkitty tiedosto läpi kokonaan.
- Tee katselmointi itse. Älä delegoi työtä aliagenteille tai muille agenteille.
- Älä muuta, lisää tai poista mitään projektin tiedostoja katselmoinnin aikana.
- Älä korjaa löytämiäsi ongelmia. Raportoi ne ja anna korjausehdotukset.
- Jokainen näkökulma käsitellään omassa osiossaan, ja jos jostain näkökulmasta ei löydy huomautettavaa, se kerrotaan perusteluineen.
- Jokaisesta löydöksestä kerrotaan tiedosto ja rivit sekä korjausehdotus.
- Raportin lopussa luetellaan kaikki läpikäydyt tiedostot.


## 2. Katselmoinnin näkökulmat

### 2.1 Suunnitteluperiaatteet

Arvioi projektin rakennetta ja koodin laatua:

- Toisteisuus: onko samaa koodia toistettu useaan kertaan?
- Riippuvuudet: onko luokkien tai muuttujien välillä tarpeettomia riippuvuuksia?
- Ylläpidettävyys: onko koodia helppo ymmärtää?


### 2.2 Testien kattavuus ja laatu

Arvioi sekä yksikkötestit että Robot Framework -testit:

- Testataanko keskeiset toiminnallisuudet?
- Onko myös virhetilanteita testattu?
- Testataanko pelin voittosäännön eri tilanteet, esim. tasapelit ja kahden voiton johto?
- Testataanko kaikkia pelimuotoja?
- Testataanko web-käyttöliittymän toiminnallisuuksia?
- Ovatko testit selkeitä ja luotettavia?

### 2.3 Tietoturva

Tarkastele erityisesti seuraavia asioita:

- Käynnistetäänkö Flask-sovellus `debug=True`-asetuksella?
- Onko koodissa kovakoodattuja salaisuuksia, kuten salasanoja?
- Validoidaanko ja tarkistetaanko käyttäjän syötteet ennen niiden käsittelyä?


## 3. Raportin muoto

Kirjoita katselmoinnin tulokset selkeäksi raportiksi seuraavalla rakenteella:
- Kerro lyhyesti projektin yleisestä laadusta ja tärkeimmistä havainnoista.
- Käsittele suunnitteluperiaatteet omassa osiossaan.
- Listaa jokainen löydös erikseen. Kerro jokaisesta mm. kuvaus,tiedoston nimi ja tarkat rivinumerot, miksi se on ongelma ja miten se kannattaa korjata.
- Jos et löydä huomautettavaa, kerro myös se ja perustele, mitä tarkastelit.
- Käsittele testit omassa osiossaan, sama rakenne kuin edelisessä osiossa.
- Käsittele tietoturva omassa osiossaan, sama rakenne kuin edellisissä osioissa.
- Kerro mahdollisista muista merkittävistä havainnoista.
- Listaa raportin lopussa kaikki katselmoinnissa läpikäydyt lähdekoodi- ja testitiedostot.
