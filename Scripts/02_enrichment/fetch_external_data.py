from datetime import date, timedelta
from pathlib import Path
import re
import unicodedata
import pandas as pd
import requests
from bs4 import BeautifulSoup


ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT_DIR / "enriched"

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; BrazilECommerceResearch/1.0)"}
YEARS = [2016, 2017, 2018]

PT_MONTHS = {
    "janeiro": 1,
    "fevereiro": 2,
    "marco": 3,
    "abril": 4,
    "maio": 5,
    "junho": 6,
    "julho": 7,
    "agosto": 8,
    "setembro": 9,
    "outubro": 10,
    "novembro": 11,
    "dezembro": 12,
}

STATE_NAME_TO_CODE = {
    "acre": ("AC", "Acre", "North"),
    "alagoas": ("AL", "Alagoas", "Northeast"),
    "amapa": ("AP", "Amapa", "North"),
    "amazonas": ("AM", "Amazonas", "North"),
    "bahia": ("BA", "Bahia", "Northeast"),
    "ceara": ("CE", "Ceara", "Northeast"),
    "distrito federal": ("DF", "Federal District", "Central-West"),
    "espirito santo": ("ES", "Espirito Santo", "Southeast"),
    "goias": ("GO", "Goias", "Central-West"),
    "maranhao": ("MA", "Maranhao", "Northeast"),
    "mato grosso": ("MT", "Mato Grosso", "Central-West"),
    "mato grosso do sul": ("MS", "Mato Grosso do Sul", "Central-West"),
    "minas gerais": ("MG", "Minas Gerais", "Southeast"),
    "para": ("PA", "Para", "North"),
    "paraiba": ("PB", "Paraiba", "Northeast"),
    "parana": ("PR", "Parana", "South"),
    "pernambuco": ("PE", "Pernambuco", "Northeast"),
    "piaui": ("PI", "Piaui", "Northeast"),
    "rio de janeiro": ("RJ", "Rio de Janeiro", "Southeast"),
    "rio grande do norte": ("RN", "Rio Grande do Norte", "Northeast"),
    "rio grande do sul": ("RS", "Rio Grande do Sul", "South"),
    "rondonia": ("RO", "Rondonia", "North"),
    "roraima": ("RR", "Roraima", "North"),
    "santa catarina": ("SC", "Santa Catarina", "South"),
    "sao paulo": ("SP", "Sao Paulo", "Southeast"),
    "sergipe": ("SE", "Sergipe", "Northeast"),
    "tocantins": ("TO", "Tocantins", "North"),
}

NATIONAL_HOLIDAY_EN = {
    "Confraternizacao mundial": "New Year's Day",
    "Carnaval": "Carnival",
    "Sexta-feira Santa": "Good Friday",
    "Pascoa": "Easter Sunday",
    "Tiradentes": "Tiradentes Day",
    "Dia do trabalho": "Labor Day",
    "Corpus Christi": "Corpus Christi",
    "Independencia do Brasil": "Independence Day",
    "Nossa Senhora Aparecida": "Our Lady of Aparecida",
    "Finados": "All Souls' Day",
    "Proclamacao da Republica": "Republic Proclamation Day",
    "Natal": "Christmas Day",
}


def strip_accents(text: str) -> str:
    norm = unicodedata.normalize("NFKD", str(text))
    return "".join(ch for ch in norm if not unicodedata.combining(ch))


def easter_sunday(year: int) -> date:
    # Anonymous Gregorian Easter algorithm
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return date(year, month, day)


def fetch_sidra_series(url: str, value_name: str) -> pd.DataFrame:
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    rows = resp.json()[1:]
    records = []
    for row in rows:
        raw_val = row.get("V")
        val = pd.to_numeric(raw_val, errors="coerce")
        state_key = strip_accents(row["D1N"]).strip().lower()
        code, en_name, region = STATE_NAME_TO_CODE[state_key]
        records.append(
            {
                "state_code": code,
                "state_name": en_name,
                "region": region,
                "period": str(row["D3C"]),
                value_name: val,
            }
        )
    return pd.DataFrame(records)


def fetch_atlas_idhm_2010() -> pd.DataFrame:
    url = "https://pt.wikipedia.org/wiki/Lista_de_unidades_federativas_do_Brasil_por_IDH"
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    tables = soup.find_all("table")
    # Table 1 contains historical IDH-M (2010 census baseline from Atlas Brasil / PNUD)
    idhm_table = tables[1]
    records = []
    for tr in idhm_table.find_all("tr")[2:]:
        cells = [td.get_text(" ", strip=True) for td in tr.find_all(["th", "td"])]
        if len(cells) < 5:
            continue
        state_key = strip_accents(cells[1]).strip().lower()
        if state_key not in STATE_NAME_TO_CODE:
            continue
        code = STATE_NAME_TO_CODE[state_key][0]
        # Columns: Pos, State, 2022, 2021, 2020, 2010, ...
        idhm_2010 = float(cells[5].replace(",", "."))
        records.append({"state_code": code, "idhm_2010": idhm_2010})
    return pd.DataFrame(records)


def build_socioeconomic_table() -> pd.DataFrame:
    print("Fetching IBGE socio-economic indicators (2016-2018)...")
    pop = fetch_sidra_series(
        "https://apisidra.ibge.gov.br/values/t/6579/n3/all/v/9324/p/2016,2017,2018",
        "population",
    ).rename(columns={"period": "year"})

    gdp = fetch_sidra_series(
        "https://apisidra.ibge.gov.br/values/t/5938/n3/all/v/37/p/2016,2017,2018",
        "gdp_thousand_brl",
    ).rename(columns={"period": "year"})

    gini = fetch_sidra_series(
        "https://apisidra.ibge.gov.br/values/t/7435/n3/all/v/10681/p/2016,2017,2018",
        "gini_index",
    ).rename(columns={"period": "year"})

    internet = fetch_sidra_series(
        "https://apisidra.ibge.gov.br/values/t/7336/n3/all/v/10659/p/2016,2017,2018/c1568/120704",
        "internet_usage_pct",
    ).rename(columns={"period": "year"})

    quarters = ",".join(f"{y}0{q}" for y in YEARS for q in (1, 2, 3, 4))
    unemp_q = fetch_sidra_series(
        f"https://apisidra.ibge.gov.br/values/t/4099/n3/all/v/4099/p/{quarters}",
        "unemployment_rate_pct",
    )
    unemp_q["year"] = unemp_q["period"].str[:4]
    unemp = (
        unemp_q.groupby(["state_code", "year"], as_index=False)["unemployment_rate_pct"]
        .mean()
        .round(2)
    )

    idhm = fetch_atlas_idhm_2010()

    df = pop.merge(gdp[["state_code", "year", "gdp_thousand_brl"]], on=["state_code", "year"])
    df = df.merge(gini[["state_code", "year", "gini_index"]], on=["state_code", "year"])
    df = df.merge(internet[["state_code", "year", "internet_usage_pct"]], on=["state_code", "year"])
    df = df.merge(unemp, on=["state_code", "year"])
    df = df.merge(idhm, on="state_code", how="left")

    df["year"] = df["year"].astype(int)
    df["population"] = df["population"].astype(int)
    df["gdp_million_brl"] = (df["gdp_thousand_brl"] / 1000.0).round(2)
    df["gdp_per_capita_brl"] = ((df["gdp_thousand_brl"] * 1000.0) / df["population"]).round(2)

    cols = [
        "year",
        "state_code",
        "state_name",
        "region",
        "population",
        "gdp_million_brl",
        "gdp_per_capita_brl",
        "gini_index",
        "internet_usage_pct",
        "unemployment_rate_pct",
        "idhm_2010",
    ]
    return df[cols].sort_values(["year", "state_code"]).reset_index(drop=True)


def fetch_national_holidays() -> list[dict]:
    print("Fetching Brazilian national holidays (2016-2018) from BrasilAPI...")
    records = []
    for year in YEARS:
        resp = requests.get(f"https://brasilapi.com.br/api/feriados/v1/{year}", headers=HEADERS, timeout=20)
        resp.raise_for_status()
        for item in resp.json():
            raw_name = re.sub(r"\s+", " ", item["name"]).strip()
            norm_name = strip_accents(raw_name)
            en_name = NATIONAL_HOLIDAY_EN.get(norm_name, norm_name)
            records.append(
                {
                    "date": item["date"],
                    "year": year,
                    "scope": "national",
                    "state_code": "ALL",
                    "holiday_name_pt": raw_name,
                    "holiday_name_en": en_name,
                    "is_mandatory": True,
                    "source": "BrasilAPI",
                }
            )
    return records


def resolve_state_holiday_date(date_text: str, year: int) -> date | None:
    clean = strip_accents(date_text).lower()
    clean = re.sub(r"\[[^\]]*\]", "", clean).strip()

    # Check Easter-relative and weekday-rule patterns first because Wikipedia cells
    # append "pode cair entre DD de mes a DD de mes" as an explanatory range.
    easter = easter_sunday(year)
    m_before = re.search(r"(\d+)\s+dias?\s+antes\s+da\s+pascoa", clean)
    if m_before:
        return easter - timedelta(days=int(m_before.group(1)))

    m_after = re.search(r"(\d+)\s+dias?\s+depois\s+da\s+pascoa", clean)
    if m_after:
        return easter + timedelta(days=int(m_after.group(1)))

    # Para: second Monday of October
    if "segunda segunda-feira de outubro" in clean:
        oct1 = date(year, 10, 1)
        first_monday_offset = (0 - oct1.weekday()) % 7
        return oct1 + timedelta(days=first_monday_offset + 7)

    # Fixed date: e.g., "22 de janeiro" or "08 de marco"
    m = re.search(r"(\d{1,2})\s+de\s+([a-z]+)", clean)
    if m:
        day = int(m.group(1))
        month = PT_MONTHS.get(m.group(2))
        if month:
            return date(year, month, day)

    return None


def translate_state_holiday(name_pt: str) -> str:
    norm = strip_accents(name_pt).lower()
    norm = re.sub(r"\[[^\]]*\]", "", norm).strip()
    replacements = [
        ("dia do catolico", "Catholic Day"),
        ("dia do evangelico", "Evangelical Day"),
        ("dia internacional da mulher", "International Women's Day"),
        ("aniversario do estado", "State Anniversary"),
        ("dia da amazonia", "Amazon Day"),
        ("assinatura do tratado de petropolis", "Treaty of Petropolis Signing"),
        ("dia de sao joao", "Saint John's Day"),
        ("vespera de sao joao", "Saint John's Eve"),
        ("dia de sao pedro", "Saint Peter's Day"),
        ("emancipacao politica", "Political Emancipation Day"),
        ("imaculada conceicao", "Immaculate Conception"),
        ("dia de sao jose", "Saint Joseph's Day"),
        ("dia de cabralzinho", "Cabralzinho Day"),
        ("criacao do territorio federal", "Creation of the Federal Territory"),
        ("elevacao do amazonas a categoria de provincia", "Elevation of Amazonas to Province"),
        ("independencia da bahia", "Bahia Independence Day"),
        ("abolicao da escravidao no ceara", "Abolition of Slavery in Ceara"),
        ("assuncao de nossa senhora", "Assumption of Mary"),
        ("fundacao de brasilia", "Founding of Brasilia"),
        ("dia de nossa senhora da penha", "Our Lady of Penha Day"),
        ("dia da colonizacao do solo espirito-santense", "Espirito Santo Colonization Day"),
        ("fundacao da cidade de goias", "Founding of Goias City"),
        ("pedra fundamental de goiania", "Goiania Cornerstone Day"),
        ("adesao do maranhao a independencia do brasil", "Maranhao Accession to Independence"),
        ("quinta-feira santa", "Maundy Thursday"),
        ("criacao do estado", "State Creation Day"),
        ("execucao de tiradentes", "Tiradentes Execution (State Day)"),
        ("adesao do para a independencia do brasil", "Para Accession to Independence"),
        ("segunda-feira pos- cirio de nazare", "Monday after Cirio de Nazare"),
        ("fundacao do estado", "State Foundation Day"),
        ("revolucao pernambucana de 1817", "Pernambucan Revolution of 1817"),
        ("dia do piaui", "Piaui Day"),
        ("carnaval", "Carnival (State Holiday)"),
        ("dia de sao jorge", "Saint George's Day"),
        ("corpus christi", "Corpus Christi (State Holiday)"),
        ("martires de cunhau e uruacu", "Martyrs of Cunhau and Uruacu"),
        ("dia do gaucho", "Gaucho Day (Farroupilha)"),
        ("dia de santa catarina de alexandria", "Saint Catherine of Alexandria Day"),
        ("dia de santa catarina", "Santa Catarina Day"),
        ("revolucao constitucionalista de 1932", "Constitutionalist Revolution of 1932"),
        ("dia da autonomia", "Autonomy Day"),
        ("nossa senhora da natividade", "Our Lady of Nativity"),
    ]
    for pt_key, en_val in replacements:
        if pt_key in norm:
            return en_val
    return norm.title()


def fetch_state_holidays() -> list[dict]:
    print("Scraping Brazilian state holidays (2016-2018)...")
    url = "https://pt.wikipedia.org/wiki/Feriados_no_Brasil"
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    records = []
    for table in soup.find_all("table"):
        headers = [th.get_text(" ", strip=True) for th in table.find_all("tr")[0].find_all(["th", "td"])]
        if headers[:2] != ["Data", "Feriado"]:
            continue

        prev_h = table.find_previous(["h2", "h3", "h4"])
        if not prev_h:
            continue
        state_key = strip_accents(prev_h.get_text(" ", strip=True)).strip().lower()
        if state_key not in STATE_NAME_TO_CODE:
            continue

        state_code = STATE_NAME_TO_CODE[state_key][0]
        for tr in table.find_all("tr")[1:]:
            cells = [td.get_text(" ", strip=True) for td in tr.find_all(["th", "td"])]
            if len(cells) < 2 or not cells[0]:
                continue
            date_text = cells[0]
            name_pt = re.sub(r"\[[^\]]*\]", "", cells[1]).strip()
            notes = cells[2] if len(cells) > 2 else ""
            is_mandatory = "ponto facultativo" not in strip_accents(notes).lower()

            for year in YEARS:
                resolved = resolve_state_holiday_date(date_text, year)
                if resolved is None:
                    continue
                records.append(
                    {
                        "date": resolved.isoformat(),
                        "year": year,
                        "scope": "state",
                        "state_code": state_code,
                        "holiday_name_pt": name_pt,
                        "holiday_name_en": translate_state_holiday(name_pt),
                        "is_mandatory": is_mandatory,
                        "source": "Wikipedia-Brazil-Holidays",
                    }
                )
    return records


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    socio_df = build_socioeconomic_table()
    socio_path = OUTPUT_DIR / "brazil_state_socioeconomic_2016_2018.csv"
    socio_df.to_csv(socio_path, index=False, encoding="utf-8")
    print(f"Saved {socio_path.name}: {socio_df.shape[0]} rows, {socio_df.shape[1]} cols")

    holidays = fetch_national_holidays() + fetch_state_holidays()
    hol_df = pd.DataFrame(holidays).sort_values(["date", "scope", "state_code"]).reset_index(drop=True)
    hol_path = OUTPUT_DIR / "brazil_holidays_2016_2018.csv"
    hol_df.to_csv(hol_path, index=False, encoding="utf-8")
    print(f"Saved {hol_path.name}: {hol_df.shape[0]} rows, {hol_df.shape[1]} cols")


if __name__ == "__main__":
    main()
