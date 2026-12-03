# Godło RP i znak BIP

Pozyskano 3 grudnia 2026 r. z oficjalnej strony głównej Biuletynu Informacji
Publicznej w portalu gov.pl, z sekcji „Materiały” na stronie
[Dla redaktorów stron podmiotowych BIP](https://www.gov.pl/web/bip/dla-redaktorow-stron-podmiotowych-bip).
Są to udostępnione tam oryginalne grafiki, bez generowania lub przerysowywania.

| Plik lokalny | Oficjalny załącznik | Format i rozmiar | Wielkość lokalna |
| --- | --- | --- | --- |
| `gov-emblem.png` | [Godło RP – logo, godlo-12.png](https://www.gov.pl/attachment/645ad262-ae1f-4155-8b8d-93a76f741cbd) | PNG RGBA, 180 × 217 px | 35 077 B |
| `bip-mark.png` | [BIP – logo, bip.png](https://www.gov.pl/attachment/231c5455-1538-4dc0-938b-e8e175a7efe8) | PNG RGBA, 185 × 79 px | 7 368 B |

Oba pobrania zwróciły HTTP 200 i `Content-Type: image/png`. Sprawdzono sygnaturę
PNG, nagłówek IHDR, sumy CRC wszystkich bloków, poprawne rozpakowanie IDAT
i zakończenie IEND. Obejrzano obrazy: godło przedstawia orła w koronie na czerwonej
tarczy, znak BIP zawiera oficjalną czerwoną grafikę. Pliki są samodzielnymi rastrami;
nie wymagają zewnętrznych fontów, zasobów ani skryptów.

Optymalizacja zmieniła wyłącznie bezstratną kompresję IDAT: strumienie po
dekompresji są identyczne bajtowo z oryginałami. Zachowano wszystkie pozostałe
bloki PNG, w tym informacje o kolorach i rozdzielczości, oraz rozmiary i kanał alfa.
Godło zmniejszono z 37 104 do 35 077 B, a znak BIP z 8 478 do 7 368 B.
Nie zmieniano kształtu, barw, proporcji, kadru ani przezroczystości.

## Sumy SHA-256

| Plik | Oryginał pobrany z gov.pl | Plik lokalny po kompresji |
| --- | --- | --- |
| `gov-emblem.png` | `c73596622639358914b059fe11f540f83bef7166e46945ea4a5abf9f86150292` | `f8bcf7cc1ca3b970361219564e59cab9fb2f0aefa9d870dabf2b8fa5088ac2c0` |
| `bip-mark.png` | `d56c719444bff845b2d788faf0ff884b8d5ef5147fc066ee0fd40afc170e23db` | `204c9a9d20c749a305674e28147556905d44cffda89bc5877d4555bf94de1643` |

## Integracja

Zachować proporcje i oryginalne barwy; nie stosować filtrów zmieniających kolor.
Pliki nadają się do małych znaków w interfejsie; nie są materiałem do dużego druku.
Proponowane teksty alternatywne: „Godło Rzeczypospolitej Polskiej” oraz
„Biuletyn Informacji Publicznej”. Odsyłacze oznaczone znakiem BIP prowadzą do
[BIP ZSP nr 6 w Tomaszowie Mazowieckim](https://zsp6tomaszow.bip.wikom.pl/).
