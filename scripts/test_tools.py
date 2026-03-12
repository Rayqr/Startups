from src.tools.tools import (
    get_top_companies_by_funding,
    get_top_companies_in_market,
    get_top_companies_in_country,
    get_market_funding_stats,
    get_series_c_markets,
    compare_companies,
)

print("\nTop funded companies:")
for row in get_top_companies_by_funding():
    print(row)

print("\nTop Software companies:")
for row in get_top_companies_in_market("Software"):
    print(row)

print("\nTop USA companies:")
for row in get_top_companies_in_country("USA"):
    print(row)

print("\nMarket funding stats:")
for row in get_market_funding_stats():
    print(row)

print("\nMarkets with the most Series C companies:")
for row in get_series_c_markets():
    print(row)

print("\nCompare Facebook and Flipkart:")
for row in compare_companies("Facebook", "Flipkart"):
    print(row)