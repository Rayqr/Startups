import pandas as pd

df = pd.read_csv("investments_VC.csv", encoding="latin1")

# 1) clean column names
df.columns = [c.strip() for c in df.columns]

# 2) clean funding column
df["funding_total_usd"] = (
    df["funding_total_usd"]
    .astype(str)
    .str.replace(",", "", regex=False)
    .replace({"nan": None, "": None})
)
df["funding_total_usd"] = pd.to_numeric(df["funding_total_usd"], errors="coerce")

# 3) parse date columns
for col in ["founded_at", "first_funding_at", "last_funding_at"]:
    df[col] = pd.to_datetime(df[col], errors="coerce")

# 4) clean market column
df["market"] = df["market"].astype(str).str.strip()

# 5) keep startup-like markets
startup_markets = [
    "Software",
    "Artificial Intelligence",
    "Internet",
    "Mobile",
    "E-Commerce",
    "Biotechnology",
    "Enterprise Software",
]

df = df[df["market"].isin(startup_markets)]

# 6) optional: keep more startup-like companies
df = df[df["founded_year"] >= 1995]

# 7) optional: remove ultra-large companies
df = df[df["funding_total_usd"] < 10_000_000_000]

# 8) drop rows with no company name
df = df.dropna(subset=["name"])

# 9) remove duplicate companies
df = df.drop_duplicates(subset=["permalink"])

print(df.info())
print(df.head())

# 10) save cleaned file
df.to_csv("cleaned_investments_VC.csv", index=False)

print("\nSaved cleaned dataset to cleaned_investments_VC.csv")