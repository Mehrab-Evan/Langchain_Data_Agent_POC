from pyspark.sql import SparkSession
import os
from dotenv import load_dotenv
from langchain.tools import tool

load_dotenv()

# Fetch variables
server = os.getenv("postgres_server")
port = 5432
database = os.getenv("postgres_database")
user = os.getenv("postgres_user")
password = os.getenv("postgres_password")

# Initialize SparkSession
spark = SparkSession.builder \
    .appName("CSV_to_PostgreSQL") \
    .config("spark.jars", "jars/postgresql-42.7.4.jar") \
    .getOrCreate()

# Folder where all CSV files are located
input_folder = "/Users/mehrabevan/Desktop/MeMac/Personal Learning Project/Langchain_Tutorial/Blob/"

def sanitize_table_name(filename: str) -> str:
    """Clean file name for safe SQL table naming."""
    name = os.path.splitext(filename)[0]  # remove extension
    name = name.lower().replace(" ", "_").replace("-", "_")
    return ''.join(c for c in name if c.isalnum() or c == "_")

@tool
def csv_to_postgresql():
    """This function or tool uploads all CSV files from Blob folder to postgresql server."""
    jdbc_url = f"jdbc:postgresql://{server}:{port}/{database}"
    properties = {
        "user": f"{user}",
        "password": f"{password}",
        "driver": "org.postgresql.Driver"
    }

    files = [f for f in os.listdir(input_folder) if f.endswith(".csv")]

    for file in files:
        file_path = os.path.join(input_folder, file)
        table_name = 'a_'+sanitize_table_name(file)

        print(f"Uploading {file} → PostgreSQL table: {table_name}")

        df = spark.read \
            .option("header", "true") \
            .option("inferSchema", "true") \
            .csv(file_path)

        df.write.jdbc(
            url=jdbc_url,
            table=table_name,
            mode="append",
            properties=properties
        )

        print(f"✅ {file} uploaded successfully.")


