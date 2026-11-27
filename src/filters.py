PAYS_EUROPE = [
    "Albania",
    "Andorra",
    "Austria",
    "Belarus",
    "Belgium",
    "Bosnia and Herzegovina",
    "Bulgaria",
    "Croatia",
    "Cyprus",
    "Czech Republic",
    "Czechia",
    "Denmark",
    "Estonia",
    "Finland",
    "France",
    "Germany",
    "Greece",
    "Hungary",
    "Iceland",
    "Ireland",
    "Isle of Man",
    "Italy",
    "Kosovo",
    "Latvia",
    "Liechtenstein",
    "Lithuania",
    "Luxembourg",
    "Malta",
    "Moldova",
    "Republic of Moldova",
    "Monaco",
    "Montenegro",
    "Netherlands",
    "North Macedonia",
    "Republic of North Macedonia",
    "Norway",
    "Poland",
    "Portugal",
    "Romania",
    "Russia",
    "Russian Federation",
    "San Marino",
    "Serbia",
    "Slovakia",
    "Slovenia",
    "Spain",
    "Sweden",
    "Switzerland",
    "Turkey",
    "Ukraine",
    "United Kingdom",
    "United Kingdom of Great Britain and Northern Ireland",
    "Vatican City"
]


def filtrer_zone(df, zone):
    """Filtre les répondants selon la zone géographique."""

    if zone == "France":
        return df[df["Country"] == "France"].copy()

    elif zone == "Europe":
        return df[df["Country"].isin(PAYS_EUROPE)].copy()

    elif zone == "Monde":
        return df.copy()

    else:
        raise ValueError(f"Zone inconnue : {zone}")