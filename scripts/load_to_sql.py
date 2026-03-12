import pandas as pd
from sqlalchemy import create_engine

# load cleaned dataset
df = pd.read_csv("cleaned_investments_VC.csv")

# create local SQLite database
engine = create_engine("sqlite:///venture_agent.db")

# write dataframe into SQL table
df.to_sql("companies", con=engine, if_exists="replace", index=False)

print("Loaded cleaned data into SQLite database: venture_agent.db")
print("Table name: companies")
print("Number of rows loaded:", len(df))