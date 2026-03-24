from __future__ import annotations

from dataclasses import dataclass, field


APP_TITLE = "Radar Agro Brasil"
APP_SUBTITLE = (
    "Monitoramento nacional de culturas com leitura operacional, comercial e logistica "
    "para todo o territorio brasileiro."
)

CUSTOM_COMMODITY_NAME = "Customizada"
DEFAULT_COMMODITY_NAME = "Milho"
DEFAULT_STATE_CODE = "MT"
DEFAULT_REGION_NAME = "MT - Sorriso"


@dataclass(frozen=True)
class CommodityProfile:
    name: str
    ticker: str
    label: str
    sack_factor: float
    color: str
    category: str
    default_basis_brl_saca: float
    news_terms: tuple[str, ...] = field(default_factory=tuple)
    price_unit: str = "cUSD/bu"


@dataclass(frozen=True)
class RegionProfile:
    name: str
    state_code: str
    state_name: str
    macro_region: str
    freight_index: float
    fertilizer_index: float
    implement_index: float
    seed_index: float
    logistics_note: str
    basis_overrides: dict[str, float] = field(default_factory=dict)
    default_basis_brl_saca: float = -3.5


COMMODITY_PROFILES: dict[str, CommodityProfile] = {
    "Milho": CommodityProfile("Milho", "ZC=F", "Milho Chicago", 25.4, "#d2a63c", "Graos", -3.2, ("milho", "safrinha", "exportacao milho brasil")),
    "Soja": CommodityProfile("Soja", "ZS=F", "Soja Chicago", 27.2155, "#689f38", "Graos", -4.3, ("soja", "farelo de soja", "demanda chinesa soja")),
    "Trigo": CommodityProfile("Trigo", "ZW=F", "Trigo Chicago", 27.2155, "#c19a6b", "Graos", -2.8, ("trigo", "moagem", "trigo brasil")),
    "Cafe Arabica": CommodityProfile("Cafe Arabica", "KC=F", "Cafe Arabica NY", 30.0, "#8d6e63", "Cafe", -1.8, ("cafe arabica", "geada cafe", "exportacao cafe")),
    "Algodao": CommodityProfile("Algodao", "CT=F", "Algodao NY", 15.0, "#90a4ae", "Fibra", -2.5, ("algodao", "pluma", "cotonicultura brasil")),
    "Acucar": CommodityProfile("Acucar", "SB=F", "Acucar NY", 50.0, "#ffcc80", "Energia e cana", -1.2, ("acucar", "etanol", "cana de acucar")),
    "Boi Gordo": CommodityProfile("Boi Gordo", "LE=F", "Live Cattle", 15.0, "#ef9a9a", "Pecuaria", -1.5, ("boi gordo", "pecuaria", "arroba do boi")),
    "Cacau": CommodityProfile("Cacau", "CC=F", "Cacau NY", 15.0, "#6d4c41", "Especialidades", -1.0, ("cacau", "amendoas de cacau", "producao de cacau")),
    "Suco de Laranja": CommodityProfile("Suco de Laranja", "OJ=F", "Orange Juice", 40.8, "#ffb74d", "Citricultura", -1.1, ("laranja", "citricultura", "suco de laranja")),
    "Arroz": CommodityProfile("Arroz", "ZR=F", "Rough Rice", 50.0, "#b0bec5", "Graos", -2.4, ("arroz", "mercado de arroz", "producao de arroz")),
}


MARKET_TICKERS = {
    "usdbrl": "BRL=X",
    "brent": "BZ=F",
    "natgas": "NG=F",
    "seeds": "CTVA",
    "implements": "DE",
    "fertilizer": "MOS",
}


REGION_PROFILES: dict[str, RegionProfile] = {
    "AC - Rio Branco": RegionProfile("Rio Branco", "AC", "Acre", "Norte", 1.16, 1.04, 1.02, 1.01, "Mercado influenciado por longas distancias e custo logistico elevado."),
    "AL - Maceio": RegionProfile("Maceio", "AL", "Alagoas", "Nordeste", 1.04, 1.01, 1.01, 1.00, "Corredor relevante para cana, distribuicao litoranea e mercado regional."),
    "AM - Manaus": RegionProfile("Manaus", "AM", "Amazonas", "Norte", 1.18, 1.05, 1.03, 1.02, "Dependencia forte de logistica fluvial e maiores custos de reposicao."),
    "AP - Macapa": RegionProfile("Macapa", "AP", "Amapa", "Norte", 1.17, 1.04, 1.03, 1.01, "Fluxo logistico mais sensivel a frete, cabotagem e disponibilidade de insumos."),
    "BA - Luis Eduardo Magalhaes": RegionProfile("Luis Eduardo Magalhaes", "BA", "Bahia", "Nordeste", 1.01, 1.00, 1.00, 1.00, "Oeste baiano com forte grao-exportacao e leitura integrada de barter e frete.", {"Soja": -4.0, "Milho": -3.1}),
    "CE - Fortaleza": RegionProfile("Fortaleza", "CE", "Ceara", "Nordeste", 1.08, 1.02, 1.02, 1.01, "Mercado regional com sensibilidade a distribuicao, porto e frete interno."),
    "DF - Brasilia": RegionProfile("Brasilia", "DF", "Distrito Federal", "Centro-Oeste", 0.97, 0.99, 1.00, 1.00, "Centro de consumo e conexao logistica com o corredor central."),
    "ES - Vitoria": RegionProfile("Vitoria", "ES", "Espirito Santo", "Sudeste", 0.95, 0.99, 1.00, 1.00, "Relevante para cafe, exportacao e integracao portuaria.", {"Cafe Arabica": -1.2}),
    "GO - Rio Verde": RegionProfile("Rio Verde", "GO", "Goias", "Centro-Oeste", 0.96, 1.00, 1.00, 1.00, "Polo agroindustrial com forte influencia de esmagamento e pecuaria.", {"Soja": -3.8, "Milho": -2.9}),
    "MA - Balsas": RegionProfile("Balsas", "MA", "Maranhao", "Nordeste", 1.03, 1.01, 1.01, 1.00, "Regiao chave do Matopiba com dependencia de corredor exportador."),
    "MG - Uberlandia": RegionProfile("Uberlandia", "MG", "Minas Gerais", "Sudeste", 0.96, 1.00, 1.00, 1.00, "Mercado diversificado com relevancia para graos, cafe e proteina.", {"Cafe Arabica": -1.3, "Milho": -2.7, "Soja": -3.4}),
    "MS - Dourados": RegionProfile("Dourados", "MS", "Mato Grosso do Sul", "Centro-Oeste", 0.98, 1.00, 1.00, 1.00, "Praca importante de graos e proteina, sensivel a exportacao e demanda industrial.", {"Milho": -3.0, "Soja": -3.9}),
    "MT - Sorriso": RegionProfile("Sorriso", "MT", "Mato Grosso", "Centro-Oeste", 1.08, 1.03, 1.00, 1.01, "Alta relevancia logistica na BR-163 e forte sensibilidade a premio e armazenagem.", {"Milho": -4.2, "Soja": -5.1, "Algodao": -3.1}),
    "PA - Santarem": RegionProfile("Santarem", "PA", "Para", "Norte", 1.02, 1.01, 1.01, 1.00, "Corredor nortista relevante para exportacao e custo de escoamento."),
    "PB - Campina Grande": RegionProfile("Campina Grande", "PB", "Paraiba", "Nordeste", 1.07, 1.01, 1.01, 1.00, "Leitura orientada ao mercado regional e custo de distribuicao."),
    "PE - Petrolina": RegionProfile("Petrolina", "PE", "Pernambuco", "Nordeste", 1.03, 1.00, 1.00, 1.00, "Relevante para fruticultura irrigada e redistribuicao regional."),
    "PI - Urucui": RegionProfile("Urucui", "PI", "Piaui", "Nordeste", 1.04, 1.01, 1.01, 1.00, "Matopiba com influencia direta de frete e janela de exportacao."),
    "PR - Cascavel": RegionProfile("Cascavel", "PR", "Parana", "Sul", 0.93, 0.99, 0.99, 0.99, "Mercado forte em cooperativas, cerealistas e integracao com porto de Paranagua.", {"Milho": -2.2, "Soja": -2.9, "Trigo": -1.7}),
    "RJ - Campos dos Goytacazes": RegionProfile("Campos dos Goytacazes", "RJ", "Rio de Janeiro", "Sudeste", 0.97, 1.00, 1.00, 1.00, "Leitura ligada a cana, distribuicao e mercado consumidor."),
    "RN - Mossoro": RegionProfile("Mossoro", "RN", "Rio Grande do Norte", "Nordeste", 1.06, 1.01, 1.01, 1.00, "Mercado regional com forte peso logistico e redistribuicao."),
    "RO - Vilhena": RegionProfile("Vilhena", "RO", "Rondonia", "Norte", 1.06, 1.02, 1.01, 1.00, "Polo de graos e pecuaria com pressao importante de frete para longas distancias."),
    "RR - Boa Vista": RegionProfile("Boa Vista", "RR", "Roraima", "Norte", 1.18, 1.05, 1.03, 1.02, "Mercado muito dependente de corredor logistico e custo de reposicao."),
    "RS - Passo Fundo": RegionProfile("Passo Fundo", "RS", "Rio Grande do Sul", "Sul", 0.92, 0.98, 0.99, 0.99, "Polo relevante para arroz, trigo e soja com leitura forte de clima.", {"Arroz": -1.9, "Trigo": -1.5, "Soja": -2.7}),
    "SC - Chapeco": RegionProfile("Chapeco", "SC", "Santa Catarina", "Sul", 0.94, 0.99, 0.99, 0.99, "Mercado integrado a proteina animal e custo de racao.", {"Milho": -2.3, "Soja": -3.0}),
    "SE - Aracaju": RegionProfile("Aracaju", "SE", "Sergipe", "Nordeste", 1.05, 1.01, 1.00, 1.00, "Mercado regional com influencia de cabotagem e redistribuicao."),
    "SP - Ribeirao Preto": RegionProfile("Ribeirao Preto", "SP", "Sao Paulo", "Sudeste", 0.95, 0.99, 1.00, 1.00, "Polo forte para cana, citros, cafe e mercado financeiro do agro.", {"Acucar": -0.9, "Cafe Arabica": -1.1, "Suco de Laranja": -0.8}),
    "TO - Palmas": RegionProfile("Palmas", "TO", "Tocantins", "Norte", 1.01, 1.00, 1.00, 1.00, "Mercado ligado ao corredor norte e ao avanco de graos no Matopiba."),
}


SENSITIVE_FACTORS = [
    {"title": "Frete e Logistica", "description": "Diesel, rodovias, disponibilidade de caminhoes e corredores de exportacao alteram basis e preco liquido."},
    {"title": "Adubo e Nutrientes", "description": "Oscilacao de fertilizantes mexe no custo de implantacao, dose e estrategia de compra antecipada."},
    {"title": "Sementes e Tecnologia", "description": "Material genetico, biotecnologia e replantio pressionam o custo por hectare e o teto produtivo."},
    {"title": "Implementos e Capex", "description": "Maquinas, manutencao e pecas afetam janela operacional, eficiencia e investimento."},
    {"title": "Clima, Cambio e Politica", "description": "Clima, dolar, juros e politica comercial alteram premio, demanda e intencao de venda."},
]


def list_state_codes() -> list[str]:
    return sorted({profile.state_code for profile in REGION_PROFILES.values()})


def list_state_names() -> dict[str, str]:
    return {profile.state_code: profile.state_name for profile in REGION_PROFILES.values()}


def get_regions_for_state(state_code: str) -> list[str]:
    return sorted(name for name, profile in REGION_PROFILES.items() if profile.state_code == state_code)


def get_region_profile(region_name: str) -> RegionProfile:
    return REGION_PROFILES[region_name]


def get_commodity_profile(commodity_name: str) -> CommodityProfile:
    return COMMODITY_PROFILES[commodity_name]


def resolve_basis(region: RegionProfile, commodity_name: str, fallback_basis: float) -> float:
    return region.basis_overrides.get(commodity_name, fallback_basis if fallback_basis is not None else region.default_basis_brl_saca)


def build_custom_commodity(
    commodity_name: str,
    ticker: str,
    sack_factor: float,
    news_terms: list[str] | None = None,
    color: str = "#60a5fa",
) -> CommodityProfile:
    cleaned_name = commodity_name.strip() or CUSTOM_COMMODITY_NAME
    return CommodityProfile(
        name=cleaned_name,
        ticker=ticker.strip().upper(),
        label=f"{cleaned_name} mercado de referencia",
        sack_factor=float(sack_factor),
        color=color,
        category="Customizada",
        default_basis_brl_saca=-2.5,
        news_terms=tuple(term.strip() for term in (news_terms or [cleaned_name]) if term.strip()),
    )
