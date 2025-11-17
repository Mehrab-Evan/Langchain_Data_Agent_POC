import psycopg2
import pandas as pd
from dotenv import load_dotenv
import os
from langchain.tools import tool

load_dotenv()

# PostgreSQL credentials from .env
server = os.getenv("postgres_server")
port = 5432
database = os.getenv("postgres_database")
user = os.getenv("postgres_user")
password = os.getenv("postgres_password")

@tool
def get_purchased_data_per_user():
    """
    Returns purchased data per user.
    Each user's total product types, quantity, and gross cost.
    """
    query = """
    SELECT username, types_of_product_count, total_quantity, gross_total_cost
    FROM get_purchased_data_by_users();
    """

    try:
        # Connect to PostgreSQL
        conn = psycopg2.connect(
            host=server,
            port=port,
            database=database,
            user=user,
            password=password
        )

        # Execute query
        df = pd.read_sql_query(query, conn)

    except Exception as e:
        return {"message": f"Error fetching data: {e}", "data": []}

    finally:
        if 'conn' in locals() and conn:
            conn.close()

    if df.empty:
        return {"message": "No data to visualize.", "data": []}

    # Return data as list of dicts
    return {
        "message": "Purchased data per users.",
        "data": df.to_dict(orient="records"),
    }
