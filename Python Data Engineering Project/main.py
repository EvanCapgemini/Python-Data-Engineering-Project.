
import pandas as pd
import sqlite3
from datetime import datetime
from bs4 import BeautifulSoup

def log_progress(message):
    with open("code_log.txt", "a") as log:
        log.write(f"{datetime.now()} - {message}\n")

def extract():
    with open("sample_table.html", "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")
    table = soup.find("table")
    df = pd.read_html(str(table))[0]
    log_progress("Data extracted from HTML.")
    return df

def transform(df):
    df.columns = ["Country", "GDP", "Population"]
    df["GDP"] = pd.to_numeric(df["GDP"], errors="coerce")
    df["Population"] = pd.to_numeric(df["Population"], errors="coerce")
    df["GDP per Capita"] = df["GDP"] * 1e6 / df["Population"]
    log_progress("Data transformed.")
    return df

def load_to_csv(df, filename):
    df.to_csv(filename, index=False)
    log_progress(f"Data saved to CSV: {filename}")

def load_to_db(df, db_name):
    conn = sqlite3.connect(db_name)
    df.to_sql("gdp_data", conn, if_exists="replace", index=False)
    conn.commit()
    conn.close()
    log_progress(f"Data loaded into database: {db_name}")

def run_sql_query(db_name):
    conn = sqlite3.connect(db_name)
    query = "SELECT Country, GDP, Population, [GDP per Capita] FROM gdp_data ORDER BY GDP DESC LIMIT 5"
    result = pd.read_sql_query(query, conn)
    result.to_csv("sql_query_result.csv", index=False)
    conn.close()
    log_progress("SQL query executed and result saved.")

if __name__ == "__main__":
    log_progress("Script started.")
    df_extracted = extract()
    print("Extracted Data:")
    print(df_extracted)

    df_transformed = transform(df_extracted)
    print("Transformed Data:")
    print(df_transformed)

    load_to_csv(df_transformed, "output.csv")
    load_to_db(df_transformed, "project.db")
    run_sql_query("project.db")
    log_progress("Script completed.")
