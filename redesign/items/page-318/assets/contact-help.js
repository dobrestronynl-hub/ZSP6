/* Data only. Replace these examples with school-approved entries before production.
   Entry schema: id, title, keywords[], answer, optional link { label, url, wp_id }.
   The interface in contact.js does not depend on these particular questions. */
window.ZSP6_CONTACT_HELP = Object.freeze({
  schemaVersion: 1,
  mode: "demo",
  items: [
    {
      id: "rekrutacja",
      title: "Gdzie znajdę informacje o rekrutacji?",
      keywords: ["rekrutacja", "nabór", "kandydat", "kandydaci", "zapisy", "terminy", "przyjęcie"],
      answer: "W tej demonstracji wskazujemy obecną stronę rekrutacji. Docelowo pojawi się tutaj krótka odpowiedź zatwierdzona przez szkołę. Nie podajemy przykładowych terminów ani zasad naboru.",
      link: { label: "Otwórz obecną stronę rekrutacji", url: "https://zsp6tom.pl/?page_id=2537", wp_id: 2537 }
    },
    {
      id: "uczniowie",
      title: "Gdzie są dokumenty i informacje dla uczniów?",
      keywords: ["uczeń", "uczniowie", "dokument", "dokumenty", "druki", "wniosek", "wnioski", "zaświadczenie"],
      answer: "To przykład odpowiedzi, która może kierować do odpowiedniego dokumentu. Na razie udostępniamy istniejący dział dla uczniów; szczegółową listę dokumentów do tej pomocy przygotuje szkoła.",
      link: { label: "Otwórz obecny dział dla uczniów", url: "https://zsp6tom.pl/?page_id=3042", wp_id: 3042 }
    },
    {
      id: "rodzice",
      title: "Gdzie znajdę informacje dla rodziców?",
      keywords: ["rodzic", "rodzice", "opiekun", "zebranie", "zebrania", "komunikaty"],
      answer: "Przykładowa odpowiedź prowadzi do obecnego działu dla rodziców. Docelowa pomoc może wskazywać konkretne komunikaty, gdy szkoła dostarczy i zatwierdzi pytania oraz odpowiedzi.",
      link: { label: "Otwórz obecny dział dla rodziców", url: "https://zsp6tom.pl/?page_id=2906", wp_id: 2906 }
    },
    {
      id: "dojazd",
      title: "Gdzie znajduje się szkoła i jak sprawdzić dojazd?",
      keywords: ["adres", "dojazd", "trasa", "mapa", "strefowa", "budynek", "szkoła"],
      answer: "Przykład oparty na publicznych danych: szkoła mieści się przy ul. Strefowej 3, 97-200 Tomaszów Mazowiecki. Sekcja „Adres i dojazd” na tej stronie zawiera odnośnik do wyznaczenia trasy.",
      link: { label: "Sprawdź dane na obecnej stronie Kontakt", url: "https://zsp6tom.pl/?page_id=318", wp_id: 318 }
    },
    {
      id: "dostepnosc",
      title: "Gdzie sprawdzę informacje o dostępności?",
      keywords: ["dostępność", "dostepnosc", "dostęp", "pomoc", "potrzeby", "deklaracja"],
      answer: "W demonstracji kierujemy do opublikowanej deklaracji dostępności. Nie dodajemy niepotwierdzonych informacji o wyposażeniu budynku ani sposobie obsługi zgłoszeń.",
      link: { label: "Otwórz deklarację dostępności", url: "https://zsp6tom.pl/?page_id=226", wp_id: 226 }
    },
    {
      id: "edoreczenia",
      title: "Gdzie znajdę adres do e-Doręczeń szkoły?",
      keywords: ["e-doręczenia", "doręczenia", "doręczeń", "ade", "pismo", "korespondencja"],
      answer: "Przykład oparty na publicznych danych: adres szkoły to AE:PL-52065-44526-BRBUT-25. Na stronie Kontakt możesz go skopiować w sekcji e-Doręczenia. Demonstracja nie przedstawia procedury składania pism.",
      link: { label: "Sprawdź adres na obecnej stronie Kontakt", url: "https://zsp6tom.pl/?page_id=318", wp_id: 318 }
    }
  ]
});
