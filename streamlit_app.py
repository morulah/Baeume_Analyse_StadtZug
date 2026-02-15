import streamlit as st
import pandas as pd

st.set_page_config(page_title="Baumarten-Analyse Stadt Zug (BA-v2)", layout="wide")

# -------------------------
# Spalten-Mapping
# -------------------------
COL = {
    "art": "scientific_name",
    "status": "status_CH",
    "genus": "genus",
    "family": "family",

    # Species counts / pcts
    "count_species_total": "count_species_total",
    "count_species_park": "count_species_park",
    "count_species_street": "count_species_street",
    "pct_species_total": "pct_species_total",
    "pct_species_park": "pct_species_park",
    "pct_species_street": "pct_species_street",

    # Genus counts / pcts
    "count_genus_total": "count_genus_total",
    "count_genus_park": "count_genus_park",
    "count_genus_street": "count_genus_street",
    "pct_genus_total": "pct_genus_all",
    "pct_genus_park": "pct_genus_park",
    "pct_genus_street": "pct_genus_street",

    # Family counts / pcts
    "count_family_total": "count_family_total",
    "count_family_park": "count_family_park",
    "count_family_street": "count_family_street",
    "pct_family_total": "pct_family_all",
    "pct_family_park": "pct_family_park",
    "pct_family_street": "pct_family_street",

    # Biodiversity index
    "biodiv_park": "biodiv_index_park",
    "biodiv_street": "biodiv_index_street",
}

LABEL = {
    "art": "Art",
    "status": "Status Schweiz",
    "genus": "Gattung",
    "family": "Familie",
    "biodiv": "Biodiversitätsindex",
}

STATUS_MAP = {
    "H": "Heimisch",
    "I": "Invasiver Neophyt",
    "W": "Potenziell invasiv/überwacht",
    "N": "Nicht heimisch",
}


# -------------------------
# Daten laden
# -------------------------
@st.cache_data
def lade_daten(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, sep=";", encoding="latin1")

    # Strings säubern
    for c in [COL["art"], COL["status"], COL["genus"], COL["family"]]:
        if c in df.columns:
            df[c] = df[c].fillna("").astype(str).str.strip()

    # Status-CH Mapping
    if COL["status"] in df.columns:
        df[COL["status"]] = df[COL["status"]].replace("", "unbekannt").fillna("unbekannt")
        df[COL["status"]] = df[COL["status"]].map(STATUS_MAP).fillna(df[COL["status"]])

    return df


def add_active_columns(df: pd.DataFrame, standort: str) -> pd.DataFrame:
    """
    Erzeugt konsistente "active"-Spalten für Auswertungen.
    Stadtweit: Biodiv = Mittelwert aus Park/Strasse; Pct/Count = total
    """
    df = df.copy()

    if standort == "Park":
        df["biodiv_index_active"] = df.get(COL["biodiv_park"])
        df["pct_species_active"] = df.get(COL["pct_species_park"])
        df["count_species_active"] = df.get(COL["count_species_park"])
        df["pct_genus_active"] = df.get(COL["pct_genus_park"])
        df["count_genus_active"] = df.get(COL["count_genus_park"])
        df["pct_family_active"] = df.get(COL["pct_family_park"])
        df["count_family_active"] = df.get(COL["count_family_park"])

    elif standort == "Strasse":
        df["biodiv_index_active"] = df.get(COL["biodiv_street"])
        df["pct_species_active"] = df.get(COL["pct_species_street"])
        df["count_species_active"] = df.get(COL["count_species_street"])
        df["pct_genus_active"] = df.get(COL["pct_genus_street"])
        df["count_genus_active"] = df.get(COL["count_genus_street"])
        df["pct_family_active"] = df.get(COL["pct_family_street"])
        df["count_family_active"] = df.get(COL["count_family_street"])

    else:
        # Stadtweit
        if COL["biodiv_park"] in df.columns and COL["biodiv_street"] in df.columns:
            df["biodiv_index_active"] = df[[COL["biodiv_park"], COL["biodiv_street"]]].mean(axis=1)
        else:
            df["biodiv_index_active"] = pd.NA

        df["pct_species_active"] = df.get(COL["pct_species_total"])
        df["count_species_active"] = df.get(COL["count_species_total"])
        df["pct_genus_active"] = df.get(COL["pct_genus_total"])
        df["count_genus_active"] = df.get(COL["count_genus_total"])
        df["pct_family_active"] = df.get(COL["pct_family_total"])
        df["count_family_active"] = df.get(COL["count_family_total"])

    return df


# -------------------------
# Steckbriefe
# -------------------------
def art_steckbrief(df: pd.DataFrame, art_name: str) -> pd.DataFrame | None:
    tmp = df[df[COL["art"]].str.lower() == art_name.lower()]
    if tmp.empty:
        tmp = df[df[COL["art"]].str.contains(art_name, case=False, na=False)]
    if tmp.empty:
        return None

    row = tmp.iloc[0]

    out = pd.DataFrame(
        {
            "Merkmal": [
                LABEL["art"],
                LABEL["status"],
                LABEL["genus"],
                LABEL["family"],
                "Artanteil (Park) (%)",
                "Artanteil (Strasse) (%)",
                f"{LABEL['biodiv']} (Park)",
                f"{LABEL['biodiv']} (Strasse)",
            ],
            "Wert": [
                row.get(COL["art"], ""),
                row.get(COL["status"], ""),
                row.get(COL["genus"], ""),
                row.get(COL["family"], ""),
                round(row.get(COL["pct_species_park"], pd.NA), 2) if pd.notna(row.get(COL["pct_species_park"], pd.NA)) else pd.NA,
                round(row.get(COL["pct_species_street"], pd.NA), 2) if pd.notna(row.get(COL["pct_species_street"], pd.NA)) else pd.NA,
                round(row.get(COL["biodiv_park"], pd.NA), 2) if pd.notna(row.get(COL["biodiv_park"], pd.NA)) else pd.NA,
                round(row.get(COL["biodiv_street"], pd.NA), 2) if pd.notna(row.get(COL["biodiv_street"], pd.NA)) else pd.NA,
            ],
        }
    )
    return out


def gattung_steckbrief(df: pd.DataFrame, genus_name: str) -> tuple[pd.DataFrame, pd.DataFrame] | tuple[None, None]:
    treffer = df[df[COL["genus"]].str.lower() == genus_name.lower()]
    if treffer.empty:
        return None, None

    ueberblick = (
        treffer[[COL["genus"], COL["pct_genus_total"], COL["pct_genus_park"], COL["pct_genus_street"]]]
        .head(1)
        .rename(
            columns={
                COL["genus"]: LABEL["genus"],
                COL["pct_genus_total"]: "Gattungsanteil Stadtweit (%)",
                COL["pct_genus_park"]: "Gattungsanteil Park (%)",
                COL["pct_genus_street"]: "Gattungsanteil Strasse (%)",
            }
        )
        .round(2)
    )

    arten = (
        treffer[[COL["art"], COL["pct_species_total"], COL["pct_species_park"], COL["pct_species_street"], COL["biodiv_park"], COL["biodiv_street"], COL["status"]]]
        .rename(
            columns={
                COL["art"]: LABEL["art"],
                COL["status"]: LABEL["status"],
                COL["pct_species_total"]: "Artanteil Stadtweit (%)",
                COL["pct_species_park"]: "Artanteil Park (%)",
                COL["pct_species_street"]: "Artanteil Strasse (%)",
                COL["biodiv_park"]: "Biodiv (Park)",
                COL["biodiv_street"]: "Biodiv (Strasse)",
            }
        )
        .sort_values(by="Artanteil Stadtweit (%)", ascending=False)
        .round(2)
    )

    return ueberblick, arten


def familie_steckbrief(df: pd.DataFrame, family_name: str) -> tuple[pd.DataFrame, pd.DataFrame] | tuple[None, None]:
    treffer = df[df[COL["family"]].str.lower() == family_name.lower()]
    if treffer.empty:
        return None, None

    ueberblick = (
        treffer[[COL["family"], COL["pct_family_total"], COL["pct_family_park"], COL["pct_family_street"]]]
        .head(1)
        .rename(
            columns={
                COL["family"]: LABEL["family"],
                COL["pct_family_total"]: "Familienanteil Stadtweit (%)",
                COL["pct_family_park"]: "Familienanteil Park (%)",
                COL["pct_family_street"]: "Familienanteil Strasse (%)",
            }
        )
        .round(2)
    )

    arten = (
        treffer[[COL["art"], COL["genus"], COL["pct_species_total"], COL["pct_species_park"], COL["pct_species_street"], COL["biodiv_park"], COL["biodiv_street"], COL["status"]]]
        .rename(
            columns={
                COL["art"]: LABEL["art"],
                COL["genus"]: LABEL["genus"],
                COL["status"]: LABEL["status"],
                COL["pct_species_total"]: "Artanteil Stadtweit (%)",
                COL["pct_species_park"]: "Artanteil Park (%)",
                COL["pct_species_street"]: "Artanteil Strasse (%)",
                COL["biodiv_park"]: "Biodiv (Park)",
                COL["biodiv_street"]: "Biodiv (Strasse)",
            }
        )
        .sort_values(by="Artanteil Stadtweit (%)", ascending=False)
        .round(2)
    )

    return ueberblick, arten


# -------------------------
# Listen / Analysen
# -------------------------
def top_biodiv(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    tmp = df[df["biodiv_index_active"].notna()].sort_values("biodiv_index_active", ascending=False).head(n)
    return (
        tmp[[COL["art"], COL["genus"], COL["family"], COL["status"], "biodiv_index_active", "pct_species_active"]]
        .rename(
            columns={
                COL["art"]: LABEL["art"],
                COL["genus"]: LABEL["genus"],
                COL["family"]: LABEL["family"],
                COL["status"]: LABEL["status"],
                "biodiv_index_active": f"{LABEL['biodiv']} (Stadtweit)",
                "pct_species_active": "Artanteil (Stadtweit) (%)",
            }
        )
        .round(2)
    )


def bottom_biodiv(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    tmp = df[df["biodiv_index_active"].notna()].sort_values("biodiv_index_active", ascending=True).head(n)
    return (
        tmp[[COL["art"], COL["genus"], COL["family"], COL["status"], "biodiv_index_active", "pct_species_active"]]
        .rename(
            columns={
                COL["art"]: LABEL["art"],
                COL["genus"]: LABEL["genus"],
                COL["family"]: LABEL["family"],
                COL["status"]: LABEL["status"],
                "biodiv_index_active": f"{LABEL['biodiv']} (Stadtweit)",
                "pct_species_active": "Artanteil (Stadtweit) (%)",
            }
        )
        .round(2)
    )


def arten_ueber_10(df: pd.DataFrame) -> pd.DataFrame:
    tmp = df[
        (df.get(COL["pct_species_total"], 0) > 10)
        | (df.get(COL["pct_species_park"], 0) > 10)
        | (df.get(COL["pct_species_street"], 0) > 10)
    ]
    return (
        tmp[[COL["art"], COL["pct_species_total"], COL["pct_species_park"], COL["pct_species_street"]]]
        .rename(
            columns={
                COL["art"]: LABEL["art"],
                COL["pct_species_total"]: "Artanteil Stadtweit (%)",
                COL["pct_species_park"]: "Artanteil Park (%)",
                COL["pct_species_street"]: "Artanteil Strasse (%)",
            }
        )
        .sort_values("Artanteil Stadtweit (%)", ascending=False)
        .round(2)
    )


def gattungen_ueber_20(df: pd.DataFrame) -> pd.DataFrame:
    tmp = df[
        (df.get(COL["pct_genus_total"], 0) > 20)
        | (df.get(COL["pct_genus_park"], 0) > 20)
        | (df.get(COL["pct_genus_street"], 0) > 20)
    ]
    return (
        tmp[[COL["genus"], COL["pct_genus_total"], COL["pct_genus_park"], COL["pct_genus_street"]]]
        .drop_duplicates(subset=[COL["genus"]])
        .rename(
            columns={
                COL["genus"]: LABEL["genus"],
                COL["pct_genus_total"]: "Gattungsanteil Stadtweit (%)",
                COL["pct_genus_park"]: "Gattungsanteil Park (%)",
                COL["pct_genus_street"]: "Gattungsanteil Strasse (%)",
            }
        )
        .sort_values("Gattungsanteil Stadtweit (%)", ascending=False)
        .round(2)
    )


def top_familie(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    stadt = (
        df.sort_values(COL["pct_family_total"], ascending=False)[[COL["family"], COL["pct_family_total"]]]
        .drop_duplicates()
        .head(1)
        .rename(columns={COL["family"]: LABEL["family"], COL["pct_family_total"]: "Anteil Stadtweit (%)"})
        .round(2)
    )
    park = (
        df.sort_values(COL["pct_family_park"], ascending=False)[[COL["family"], COL["pct_family_park"]]]
        .drop_duplicates()
        .head(1)
        .rename(columns={COL["family"]: LABEL["family"], COL["pct_family_park"]: "Anteil Park (%)"})
        .round(2)
    )
    strasse = (
        df.sort_values(COL["pct_family_street"], ascending=False)[[COL["family"], COL["pct_family_street"]]]
        .drop_duplicates()
        .head(1)
        .rename(columns={COL["family"]: LABEL["family"], COL["pct_family_street"]: "Anteil Strasse (%)"})
        .round(2)
    )
    return stadt, park, strasse


def empfehlungen_fuer_standort(df_raw: pd.DataFrame, standort: str, biodiv_min: float = 4.0, selten_max_pct: float = 5.0) -> pd.DataFrame:
    tmp = add_active_columns(df_raw, standort)

    tmp = tmp[
        (tmp["biodiv_index_active"].notna())
        & (tmp["biodiv_index_active"] >= biodiv_min)
        & (tmp["pct_species_active"].notna())
        & (tmp["pct_species_active"] < selten_max_pct)
        & (tmp["pct_genus_active"].notna())
        & (tmp["pct_genus_active"] <= 20)
        & (tmp["pct_family_active"].notna())
        & (tmp["pct_family_active"] <= 30)
    ].sort_values("biodiv_index_active", ascending=False)

    return (
        tmp[
            [
                COL["art"],
                COL["genus"],
                COL["family"],
                COL["status"],
                COL["biodiv_park"],
                COL["biodiv_street"],
                "biodiv_index_active",
                "pct_species_active",
                "pct_genus_active",
                "pct_family_active",
            ]
        ]
        .rename(
            columns={
                COL["art"]: LABEL["art"],
                COL["genus"]: LABEL["genus"],
                COL["family"]: LABEL["family"],
                COL["status"]: LABEL["status"],
                COL["biodiv_park"]: "Biodiv (Park)",
                COL["biodiv_street"]: "Biodiv (Strasse)",
                "biodiv_index_active": f"{LABEL['biodiv']} ({standort})",
                "pct_species_active": f"Artanteil ({standort}) (%)",
                "pct_genus_active": f"Gattungsanteil ({standort}) (%)",
                "pct_family_active": f"Familienanteil ({standort}) (%)",
            }
        )
        .round(2)
    )


# -------------------------
# Quickcheck (fixe Schwellen, unabhängig von Slidern)
# -------------------------
def quickcheck_art(df_raw: pd.DataFrame, art_name: str) -> dict | None:
    tmp = df_raw[df_raw[COL["art"]].str.lower() == art_name.lower()]
    if tmp.empty:
        tmp = df_raw[df_raw[COL["art"]].str.contains(art_name, case=False, na=False)]
    if tmp.empty:
        return None

    row = tmp.iloc[0]

    biodiv_park = row.get(COL["biodiv_park"], pd.NA)
    biodiv_street = row.get(COL["biodiv_street"], pd.NA)

    pct_sp_park = row.get(COL["pct_species_park"], pd.NA)
    pct_sp_street = row.get(COL["pct_species_street"], pd.NA)

    pct_gen_park = row.get(COL["pct_genus_park"], pd.NA)
    pct_gen_street = row.get(COL["pct_genus_street"], pd.NA)

    pct_fam_park = row.get(COL["pct_family_park"], pd.NA)
    pct_fam_street = row.get(COL["pct_family_street"], pd.NA)

    # 10/20/30 Checks (Anzeige)
    art_ok_park = pd.notna(pct_sp_park) and pct_sp_park <= 10
    art_ok_street = pd.notna(pct_sp_street) and pct_sp_street <= 10
    gen_ok_park = pd.notna(pct_gen_park) and pct_gen_park <= 20
    gen_ok_street = pd.notna(pct_gen_street) and pct_gen_street <= 20
    fam_ok_park = pd.notna(pct_fam_park) and pct_fam_park <= 30
    fam_ok_street = pd.notna(pct_fam_street) and pct_fam_street <= 30

    BIODIV_MIN = 4.0
    SELTEN_MAX = 5.0

    ok_park = art_ok_park and gen_ok_park and fam_ok_park
    ok_street = art_ok_street and gen_ok_street and fam_ok_street

    sehr_park = (pd.notna(biodiv_park) and biodiv_park >= BIODIV_MIN and pd.notna(pct_sp_park) and pct_sp_park < SELTEN_MAX and ok_park)
    sehr_street = (pd.notna(biodiv_street) and biodiv_street >= BIODIV_MIN and pd.notna(pct_sp_street) and pct_sp_street < SELTEN_MAX and ok_street)

    geeignet_park = (pd.notna(biodiv_park) and biodiv_park >= BIODIV_MIN and ok_park)
    geeignet_street = (pd.notna(biodiv_street) and biodiv_street >= BIODIV_MIN and ok_street)

    def stufe(sehr: bool, geeignet: bool) -> str:
        if sehr:
            return "Sehr geeignet"
        if geeignet:
            return "Geeignet"
        return "Nicht priorisieren"

    return {
        "Art": row.get(COL["art"], ""),
        "Status": row.get(COL["status"], ""),
        "Gattung": row.get(COL["genus"], ""),
        "Familie": row.get(COL["family"], ""),
        "Biodiv_Park": biodiv_park,
        "Biodiv_Strasse": biodiv_street,
        "Artanteil_park": pct_sp_park,
        "Artanteil_street": pct_sp_street,
        "Gattungsanteil_park": pct_gen_park,
        "Gattungsanteil_street": pct_gen_street,
        "Familienanteil_park": pct_fam_park,
        "Familienanteil_street": pct_fam_street,
        "OK_Art_park": art_ok_park,
        "OK_Art_street": art_ok_street,
        "OK_Genus_park": gen_ok_park,
        "OK_Genus_street": gen_ok_street,
        "OK_Family_park": fam_ok_park,
        "OK_Family_street": fam_ok_street,
        "Prior_Park": stufe(sehr_park, geeignet_park),
        "Prior_Strasse": stufe(sehr_street, geeignet_street),
    }


# -------------------------
# UI
# -------------------------
st.title("Baumarten-Analyse & Empfehlungstool – Stadt Zug")
st.write("Interaktive Webapplikation zur Analyse und Empfehlung von Stadtbaumarten (Park/Strasse).")

data_path = "art_merged_final.csv"
df_raw = lade_daten(data_path)
df_stadtweit = add_active_columns(df_raw, "Stadtweit")

tab1, tab2, tab3, tab4 = st.tabs(["Steckbriefe", "Top/Bottom Biodiv", "10/20/30-Regel", "Empfehlungen"])

with tab1:
    c1, c2, c3 = st.columns(3)

    with c1:
        st.subheader("Art-Steckbrief")
        art_input = st.text_input("Wissenschaftlichen Artnamen eingeben (z. B. Acer campestre):", key="art_input")
        if art_input:
            steck = art_steckbrief(df_raw, art_input)
            if steck is None:
                st.warning("Keine passende Art gefunden.")
            else:
                st.table(steck)

    with c2:
        st.subheader("Gattungs-Steckbrief")
        genus_input = st.text_input("Gattungsname (z. B. Acer):", key="genus_input")
        if genus_input:
            ueberblick, arten = gattung_steckbrief(df_raw, genus_input)
            if ueberblick is None:
                st.warning("Keine passende Gattung gefunden.")
            else:
                st.markdown("**Überblick**")
                st.dataframe(ueberblick, use_container_width=True)
                st.markdown("**Arten der Gattung**")
                st.dataframe(arten, use_container_width=True)

    with c3:
        st.subheader("Familien-Steckbrief")
        fam_input = st.text_input("Familienname (z. B. Sapindaceae):", key="family_input")
        if fam_input:
            ueberblick, arten = familie_steckbrief(df_raw, fam_input)
            if ueberblick is None:
                st.warning("Keine passende Familie gefunden.")
            else:
                st.markdown("**Überblick**")
                st.dataframe(ueberblick, use_container_width=True)
                st.markdown("**Arten der Familie**")
                st.dataframe(arten, use_container_width=True)

with tab2:
    st.subheader("Top 10 Baumarten nach Biodiversitätsindex (Stadtweit)")
    st.dataframe(top_biodiv(df_stadtweit, 10), use_container_width=True)

    st.subheader("Bottom 10 Baumarten nach Biodiversitätsindex (Stadtweit)")
    st.dataframe(bottom_biodiv(df_stadtweit, 10), use_container_width=True)

with tab3:
    st.subheader("Arten > 10% Anteil (Art-Ebene)")
    st.dataframe(arten_ueber_10(df_stadtweit), use_container_width=True)

    st.subheader("Gattungen > 20% Anteil (Gattungsebene)")
    st.dataframe(gattungen_ueber_20(df_stadtweit), use_container_width=True)

    st.subheader("Häufigste Familie (nahe 30%-Grenze)")
    st.write("Häufigste Familie je Bezugsebene:")
    stadt, park, strasse = top_familie(df_stadtweit)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("**Stadtweit**")
        st.dataframe(stadt, use_container_width=True)
    with c2:
        st.markdown("**Park**")
        st.dataframe(park, use_container_width=True)
    with c3:
        st.markdown("**Strasse**")
        st.dataframe(strasse, use_container_width=True)

with tab4:
    st.subheader("Empfehlungen – Park & Strasse (separat)")
    st.caption("Kriterien je Standort: Biodiversitätsindex ≥ Schwelle, Artanteil < Schwelle, Gattungsanteil ≤ 20%, Familienanteil ≤ 30%.")

    left, right = st.columns(2)

    with left:
        st.markdown("## Parkebene")
        biodiv_min_park = st.slider("Mindest-Biodiversitätsindex (Park)", 1.0, 6.0, 4.0, 0.5, key="biodiv_min_park")
        selten_max_park = st.slider("Max. Artanteil (Park) in %", 0.1, 20.0, 5.0, 0.5, key="selten_max_park")
        st.dataframe(
            empfehlungen_fuer_standort(df_raw, "Park", biodiv_min=biodiv_min_park, selten_max_pct=selten_max_park),
            use_container_width=True
        )

    with right:
        st.markdown("## Strassenebene")
        biodiv_min_street = st.slider("Mindest-Biodiversitätsindex (Strasse)", 1.0, 6.0, 4.0, 0.5, key="biodiv_min_street")
        selten_max_street = st.slider("Max. Artanteil (Strasse) in %", 0.1, 20.0, 5.0, 0.5, key="selten_max_street")
        st.dataframe(
            empfehlungen_fuer_standort(df_raw, "Strasse", biodiv_min=biodiv_min_street, selten_max_pct=selten_max_street),
            use_container_width=True
        )

    st.divider()
    st.subheader("Interaktive Auswertung einer Baumart")

    art_q = st.text_input("Wissenschaftlichen Artnamen eingeben (z. B. Acer campestre):", key="quickcheck_art_input")

    if art_q:
        res = quickcheck_art(df_raw, art_q)

        if res is None:
            st.warning("Keine passende Art gefunden.")
        else:
            st.markdown(f"### {res['Art']}")
            st.caption(f"{res['Gattung']} · {res['Familie']} · {res['Status']}")

            c1, c2 = st.columns(2)
            with c1:
                st.metric("Biodiversitätsindex (Park)", value=f"{res['Biodiv_Park']:.2f}" if pd.notna(res["Biodiv_Park"]) else "NA")
            with c2:
                st.metric("Biodiversitätsindex (Strasse)", value=f"{res['Biodiv_Strasse']:.2f}" if pd.notna(res["Biodiv_Strasse"]) else "NA")

            st.markdown("#### Anteile (%)")
            anteile = pd.DataFrame(
                {
                    "Ebene": ["Art", "Gattung", "Familie"],
                    "Park": [res["Artanteil_park"], res["Gattungsanteil_park"], res["Familienanteil_park"]],
                    "Strasse": [res["Artanteil_street"], res["Gattungsanteil_street"], res["Familienanteil_street"]],
                }
            ).round(2)
            st.dataframe(anteile, use_container_width=True)

            st.markdown("#### 10/20/30-Regel (Check)")
            check = pd.DataFrame(
                {
                    "Ebene": ["Art (≤10%)", "Gattung (≤20%)", "Familie (≤30%)"],
                    "Park": [
                        "OK" if res["OK_Art_park"] else "Überschreitung",
                        "OK" if res["OK_Genus_park"] else "Überschreitung",
                        "OK" if res["OK_Family_park"] else "Überschreitung",
                    ],
                    "Strasse": [
                        "OK" if res["OK_Art_street"] else "Überschreitung",
                        "OK" if res["OK_Genus_street"] else "Überschreitung",
                        "OK" if res["OK_Family_street"] else "Überschreitung",
                    ],
                }
            )
            st.dataframe(check, use_container_width=True)

            st.markdown("#### Erhöhung des Bestands")
            p1, p2 = st.columns(2)
            with p1:
                st.write("**Park:**", res["Prior_Park"])
            with p2:
                st.write("**Strasse:**", res["Prior_Strasse"])

            st.markdown(
                """
**Einstufung der Priorisierung:**
- **Sehr geeignet:** Biodiversitätsindex ≥ 4, Artanteil < 5 % und 10/20/30-Regel eingehalten  
- **Geeignet:** Biodiversitätsindex ≥ 4 und 10/20/30-Regel eingehalten  
- **Nicht priorisieren:** eine oder mehrere Bedingungen nicht erfüllt
"""
            )

st.divider()
st.subheader("Biodiversitätsindex – Erklärung")
biodiv_info = pd.DataFrame(
    {
        "Indexwert": [1, 2, 3, 4, 5, 6],
        "Bedeutung": [
            "nicht wertvoll",
            "geringe Bedeutung",
            "mittlere Bedeutung",
            "hohe Bedeutung",
            "sehr hohe Bedeutung",
            "sehr hohe Bedeutung (Parkbäume)",
        ],
    }
)
st.table(biodiv_info)

st.divider()
st.markdown(
    """
---
### Kontext & Quellenangaben

**Autor:** Adrian Hürlimann  
**Studiengang:** Bachelor Umweltingenieurwesen  
**Institution:** Zürcher Hochschule für Angewandte Wissenschaften (ZHAW)  
**Departement:** Life Sciences und Facility Management (LSFM)  

Diese Webapplikation ist Bestandteil der **Bachelorarbeit**
 *Standortgerechte Stadtbäume in der Stadt Zug* sowie des  
**Semesterprojekts Angewandte Geoinformatik** mit dem Titel:  
*Analyse und Empfehlung von Stadtbaumarten (Stadt Zug)*

---

**Datenquellen & Referenzen:**
- Baumkataster: WSL / kantonale Fachstellen  
- Biodiversitätsindex Stadtbäume (2021)  
- OpenStreetMap (Park- und Strassenflächen)  
- Santamour, F. S. (1990): *Trees for Urban Planting: Diversity, Uniformity, and Common Sense*  
  (US National Arboretum) – Ursprung der 10/20/30-Regel  

---

**Hinweis:**  
Die 10/20/30-Regel stellt eine empfohlene Richtgrösse zur Förderung der Baumartenvielfalt dar  
und ist nicht als starre Vorgabe zu verstehen.
"""
)
