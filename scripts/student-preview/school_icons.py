"""Hand drawn school pictograms, always paired with a visible text label."""

# Each drawing has an ink outline and a separate orange detail. The geometry
# uses the same 24 unit grid and the same open corners across the four trades.
DRAWINGS = {
    "shortcuts": ("M3.5 5.5h17v13h-17z M9 5.5v13", "M12 9.5h5m-5 4h3"),
    "journal": ("M4 4.5h12a3 3 0 0 1 3 3v12H7a3 3 0 0 1-3-3z M4 16.5a3 3 0 0 1 3-3h12", "M13 4.5v6l2-1.6 2 1.6v-6"),
    "timetable": ("M3.5 6.5h17v14h-17z M3.5 10.5h17 M8 3.5v5m8-5v5", "M7 14h3m3 0h3m-9 3.5h3"),
    "changes": ("M3.5 8h13a3 3 0 0 1 3 3 M20.5 16h-13a3 3 0 0 1-3-3", "m13.5 5-3 3 3 3m-3 2 3 3-3 3"),
    "library": ("M3.5 5.5h4v14h-4z M8 6.5h4v13H8z M13 6l3.8-1 3.7 13.7-3.8 1z", "M4 15h3m2-5h2m4.5 0 2.4-.7"),
    "trophy": ("M7 4h10v5.5a5 5 0 0 1-10 0z M7 6H3.5v2a4 4 0 0 0 4 4M17 6h3.5v2a4 4 0 0 1-4 4 M12 14.5v4", "M8 20h8m-6-12 1.5 1.5L14 7"),
    "info": ("M19.5 15.5a8.5 8.5 0 1 0-5.8 4.9l5.8 1-1.3-3.5", "M12 10.5v5m0-8.5v.1"),
    "community": ("M5 4.5h12a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H9l-4.5 3V14A2 2 0 0 1 3 12V6.5a2 2 0 0 1 2-2z M10 17h6l4 3v-4", "M7.5 8.5h7m-7 3h4"),
    "camera": ("M3 8h4l1.5-3h6L16 8h5v11H3z M15.5 13.5a3.5 3.5 0 1 1-7 0 3.5 3.5 0 0 1 7 0", "M17 10.5h1.5m-8 3a1.5 1.5 0 0 1 1.5-1.5"),
    "film": ("M3.5 10h17v10h-17z M3.5 10 3 5.8l16.6-2.2.6 4.2z", "m8 5-.9 3.5M14 4.2l-.9 3.5m-3 5.5 4 2.2-4 2.2z"),
    "play": ("M3.5 5.5h17v13h-17z", "m10 8.5 5 3.5-5 3.5z"),
    "project": ("m3.3 7 8.7-4 8.7 4-8.7 4z M3.3 11 12 15l8.7-4 M3.3 15 12 19l8.7-4", "M16.4 9v5"),
    "reading": ("M3.5 5.5c3-.5 6-.2 8.5 2 2.5-2.2 5.5-2.5 8.5-2v13c-3-.6-6-.2-8.5 1.3-2.5-1.5-5.5-1.9-8.5-1.3z M12 7.5v12", "m15 10 3-.8m-3 3.5 3-.8"),
    "health": ("M12 20 4.5 13A5 5 0 0 1 12 6.3a5 5 0 0 1 7.5 6.7z", "M6 12h3.3l1.5-3 2.2 6 1.7-3H18"),
    "education": ("m2.8 9 9.2-5 9.2 5-9.2 5z M6 11v5c3 2.8 9 2.8 12 0v-5", "M20.7 10v6"),
    "brush": ("M9.5 14.5 17.8 4a1.3 1.3 0 0 1 2 1.6L12 16z M9.5 14.5c-3.5-.6-4.6 1.7-4.7 3.5-.1 1.1-.6 2-1.6 2.5 4.3.8 8.2-.8 8.8-4.5", "m12.2 11.2 2.3 1.8M5.2 18.6l1.8-.5"),
    "print": ("M6 9V3.5h12V9 M6.5 17H3.5v-8h17v8h-3 M7 14h10v6.5H7z", "M9.5 17.2h5m1.5-5.8h1.7"),
    "scissors": ("M9.5 16.8a3 3 0 1 1-6 0 3 3 0 0 1 6 0zm11 0a3 3 0 1 1-6 0 3 3 0 0 1 6 0z M8.7 14.7l9-10.8M15.3 14.7l-4-4.8", "m6.2 4.1 3.3 4m2.6 2.8.1.1"),
    "work": ("M3.5 7h17v13h-17z M8.5 7V4h7v3 M3.5 11.3l5.5 2h6l5.5-2", "M10 12.5h4V15h-4z"),
    "calendar": ("M3.5 6h17v14h-17z M3.5 10h17 M8 3.5v5m8-5v5", "m8.5 15 2.2 2.2 4.8-5"),
    "news": ("M4 4.5h14v14a2 2 0 0 0 2 2H6a2 2 0 0 1-2-2z M18 8.5h3v10a2 2 0 0 1-2 2", "M7 8h8m-8 4h3v3H7zm5 .3h3m-3 2.6h3"),
    "folder": ("M3.5 6h6l2 2h9v12h-17z", "m7 15 2.5-2.5 2.5 2.5m-2.5-2.5V18"),
}


def icon(name):
    """Return decorative inline SVG; the adjacent link or heading supplies its name."""
    outline, detail = DRAWINGS[name]
    return (f'<svg class="school-icon" data-icon="{name}" viewBox="0 0 24 24" width="24" height="24" '
            'aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.65" '
            f'stroke-linecap="round" stroke-linejoin="round"><path d="{outline}"/>'
            f'<path class="school-icon-detail" d="{detail}"/></svg>')

