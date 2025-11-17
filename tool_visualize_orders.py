import psycopg2
import pandas as pd
from dotenv import load_dotenv
import os
from langchain.tools import tool

load_dotenv()

server = os.getenv("postgres_server")
port = 5432
database = os.getenv("postgres_database")
user = os.getenv("postgres_user")
password = os.getenv("postgres_password")

@tool
def visualization():
    """Returns user purchase summary data for visualization in frontend"""
    conn = psycopg2.connect(
        host=server,
        port=port,
        database=database,
        user=user,
        password=password
    )

    query = """
    SELECT username, total_purchased, gross_total_cost
    FROM get_user_purchase_summary();
    """
    df = pd.read_sql(query, conn)
    conn.close()

    if df.empty:
        return {"message": "No data to visualize.", "data": []}

    # Return data as list of dicts for frontend

    return {
        "message": "Data fetched successfully for visualization.",
        "data": df.to_dict(orient="records"),
    }
