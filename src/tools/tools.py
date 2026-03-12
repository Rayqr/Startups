from sqlalchemy import create_engine, text

engine = create_engine("sqlite:///data/venture_agent.db")


def run_sql_query(query: str):
    with engine.connect() as conn:
        result = conn.execute(text(query))
        rows = result.fetchall()
    return rows


def get_top_companies_by_funding(limit: int = 10):
    query = f"""
    SELECT name, market, funding_total_usd, country_code
    FROM companies
    WHERE funding_total_usd IS NOT NULL
      AND market IS NOT NULL
    ORDER BY funding_total_usd DESC
    LIMIT {limit}
    """
    return run_sql_query(query)


def get_top_companies_by_market(market: str, limit: int = 10):
    query = f"""
    SELECT name, market, funding_total_usd, funding_rounds, country_code
    FROM companies
    WHERE market = '{market}'
      AND funding_total_usd IS NOT NULL
    ORDER BY funding_total_usd DESC
    LIMIT {limit}
    """
    return run_sql_query(query)


def get_top_companies_by_country(country_code: str, limit: int = 10):
    query = f"""
    SELECT name, market, funding_total_usd, country_code
    FROM companies
    WHERE country_code = '{country_code}'
      AND funding_total_usd IS NOT NULL
    ORDER BY funding_total_usd DESC
    LIMIT {limit}
    """
    return run_sql_query(query)


def get_market_funding_stats(limit: int = 10):
    query = f"""
    SELECT
        market,
        COUNT(*) AS company_count,
        AVG(funding_total_usd) AS avg_funding,
        MAX(funding_total_usd) AS max_funding
    FROM companies
    WHERE market IS NOT NULL
      AND funding_total_usd IS NOT NULL
    GROUP BY market
    HAVING COUNT(*) >= 5
    ORDER BY avg_funding DESC
    LIMIT {limit}
    """
    return run_sql_query(query)


def get_series_c_markets(limit: int = 10):
    query = f"""
    SELECT
        market,
        COUNT(*) AS series_c_or_beyond_count
    FROM companies
    WHERE market IS NOT NULL
      AND round_C > 1
    GROUP BY market
    ORDER BY series_c_or_beyond_count DESC
    LIMIT {limit}
    """
    return run_sql_query(query)


def get_company_funding_profile(company_name: str):
    query = f"""
    SELECT
        name,
        market,
        funding_total_usd,
        funding_rounds,
        country_code,
        founded_year,
        status
    FROM companies
    WHERE name LIKE '%{company_name}%'
    """
    return run_sql_query(query)

def compare_two_companies(company1: str, company2: str):
    query = f"""
    SELECT
        name,
        market,
        funding_total_usd,
        funding_rounds,
        country_code,
        founded_year,
        status
    FROM companies
    WHERE name LIKE '%{company1}%'
       OR name LIKE '%{company2}%'
    """
    return run_sql_query(query)