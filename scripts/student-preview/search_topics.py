"""Common Polish school queries which lead to the corresponding public pages."""
TOPICS = {
    "page-226": "dostępność cyfrowa dostępności cyfrowej ułatwienia klawiatura",
    "page-291": "dyrektor wicedyrektor kierownictwo dyrekcji",
    "page-295": "grono pedagogiczne nauczyciele nauczycieli kadra pracownicy przedmioty",
    "page-297": "godziny pedagoga pedagogiem gabinet dyżur dyżury konsultacje pomoc wsparcie",
    "page-304": "doradztwo zawodowe doradcy wybór zawodu",
    "page-306": "samorządu samorząd uczniów wybory",
    "page-316": "godziny psychologa psychologiem gabinet dyżur dyżury konsultacje pomoc wsparcie",
    "page-318": "sekretariat sekretariatu telefon numer e-mail email adres dojazd mapa trasa kontakt",
    "page-13211": "FAQ najczęstsze pytania odpowiedzi",
    "page-498": "dofinansowanie fundusze europejskie projekty UE",
    "page-1749": "dofinansowanie funduszy europejskich projekty UE",
    "page-2537": "rekrutacji kandydat kandydaci nabór zapisy przyjęcia dokumenty",
    "page-2775": "biblioteki czytelnia książki wypożyczanie",
    "page-2889": "matura matury egzamin maturalny maturzysta",
    "page-2906": "rodzice rodziców rada rodziców",
    "page-3042": "legitymacja legitymacji e-legitymacja duplikat duplikatu zdjęcie zdjęcia fotografia wniosek podanie podania kalendarz dni wolne praktyki praktyk zawodowych",
    "page-3458": "wychowawca wychowawców klas",
    "page-3467": "liceum sztuk plastycznych plastyk plastyczne",
    "page-3520": "technik grafiki i poligrafii cyfrowej",
    "page-23255": "technik usług fryzjerskich fryzjerstwo",
    "page-23259": "technik fotografii i multimediów fotografia",
    "page-25858": "administratora danych osobowych prywatność RODO",
    "post-23120": "aktualności aktualne wydarzenia wiadomości",
}

def search_items(items):
    return [dict(item, title="Grono pedagogiczne" if key == "page-295" else item["title"],
                 keywords=[*item.get("keywords", []), TOPICS.get(key, "")]) for key, item in items.items()]

