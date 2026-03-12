from sqlalchemy import create_engine, text

# connect to the SQLite database
engine = create_engine("sqlite:///data/venture_agent.db")

def run_query(query: str):
    with engine.connect() as conn:
        result = conn.execute(text(query))
        rows = result.fetchall()
    return rows


if __name__ == "__main__":

    query = """
    SELECT name, market, funding_total_usd, country_code
    FROM companies
    WHERE funding_total_usd IS NOT NULL
    ORDER BY funding_total_usd DESC
    LIMIT 10
    """

    rows = run_query(query)

    print("\nTop funded companies:\n")

    for row in rows:
        print(row)