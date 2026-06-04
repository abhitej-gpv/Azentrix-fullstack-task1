import os
import json
import logging
import sqlite3
import pandas as pd
import requests

# Ensure logs folder exists
log_dir = os.path.join(os.path.dirname(__file__), 'logs')
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, 'pipeline.log')

# Configure logging as per Step 9 specifications
logging.basicConfig(
    filename=log_file,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Constants
URL = "https://jsonplaceholder.typicode.com/users"
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
DB_DIR = os.path.join(os.path.dirname(__file__), 'database')
DB_PATH = os.path.join(DB_DIR, 'users.db')

def save_raw_json(data):
    """Saves the raw fetched user data to data/users.json."""
    os.makedirs(DATA_DIR, exist_ok=True)
    json_path = os.path.join(DATA_DIR, 'users.json')
    try:
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        raise Exception(f"Failed to save raw JSON file: {str(e)}")

def transform_data(users_data):
    """Applies required transformations using Pandas and returns a cleaned DataFrame."""
    try:
        df = pd.DataFrame(users_data)
        
        # Step 7: Normalize Formats
        df["email"] = df["email"].str.lower()
        df["website"] = df["website"].str.lower()
        df["name"] = df["name"].str.title()
        
        # Flatten nested objects
        df["city"] = df["address"].apply(lambda x: x["city"])
        df["company"] = df["company"].apply(lambda x: x["name"])
        
        # Derived Column 1: Email Domain
        df["email_domain"] = df["email"].apply(lambda x: x.split("@")[1])
        
        # Derived Column 2: Website Extension
        df["website_extension"] = df["website"].apply(lambda x: x.split(".")[-1])
        
        # Derived Column 3: Username Length
        df["username_length"] = df["username"].apply(len)
        
        # Select and order final columns
        columns_to_keep = [
            "id", "name", "username", "email", "phone", 
            "website", "company", "city", "email_domain", 
            "website_extension", "username_length"
        ]
        df_transformed = df[columns_to_keep].copy()
        
        # Step 6: Handle Null Values
        df_transformed.fillna("Unknown", inplace=True)
        
        return df_transformed
    except Exception as e:
        raise Exception(f"DataFrame Transformation Error: {str(e)}")

def save_transformed_json(df):
    """Saves the transformed DataFrame to data/transformed_users.json."""
    os.makedirs(DATA_DIR, exist_ok=True)
    json_path = os.path.join(DATA_DIR, 'transformed_users.json')
    try:
        df.to_json(json_path, orient='records', indent=4)
    except Exception as e:
        raise Exception(f"Failed to save transformed JSON file: {str(e)}")

def save_transformed_csv(df):
    """Saves the transformed DataFrame to data/transformed_users.csv."""
    os.makedirs(DATA_DIR, exist_ok=True)
    csv_path = os.path.join(DATA_DIR, 'transformed_users.csv')
    try:
        df.to_csv(csv_path, index=False)
    except Exception as e:
        raise Exception(f"Failed to save transformed CSV file: {str(e)}")

def save_to_database(df):
    """Loads the transformed DataFrame into the SQLite database."""
    os.makedirs(DB_DIR, exist_ok=True)
    try:
        conn = sqlite3.connect(DB_PATH)
        df.to_sql(
            "users",
            conn,
            if_exists="replace",
            index=False
        )
        conn.close()
    except Exception as e:
        raise Exception(f"Database load failed: {str(e)}")

def verify_database():
    """Verifies that data is loaded successfully by reading it back from the database."""
    try:
        conn = sqlite3.connect(DB_PATH)
        result = pd.read_sql("SELECT * FROM users", conn)
        conn.close()
        
        print("\n" + "="*60)
        print("    DATABASE VERIFICATION: CLEAN RECORD VIEW (Top 3 Users)   ")
        print("="*60)
        
        # Display each row in a clear structured card format
        for i, row in result.head(3).iterrows():
            print(f"\n[Record #{i + 1} - Database ID: {row['id']}]")
            print(f"  - Name              : {row['name']}")
            print(f"  - Username          : {row['username']} (Length: {row['username_length']})")
            print(f"  - Email             : {row['email']} (Domain: {row['email_domain']})")
            print(f"  - Phone             : {row['phone']}")
            print(f"  - Website           : {row['website']} (Ext: {row['website_extension']})")
            print(f"  - Company           : {row['company']}")
            print(f"  - City              : {row['city']}")
        print("\n" + "="*60 + "\n")
    except Exception as e:
        raise Exception(f"Database verification failed: {str(e)}")

def fetch_users():
    """Fetches user data from the jsonplaceholder API."""
    try:
        response = requests.get(URL, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        raise Exception(f"API Connection Error: {str(e)}")

def etl_pipeline():
    """Wrapper function to execute and log the entire ETL pipeline."""
    try:
        # 1. Extract
        users = fetch_users()
        save_raw_json(users)
        
        # 2. Transform & Normalize
        df_transformed = transform_data(users)
        
        # 3. Export Formats
        save_transformed_json(df_transformed)
        save_transformed_csv(df_transformed)
        
        # 4. Load & Verify
        save_to_database(df_transformed)
        verify_database()
        
        # Log SUCCESS with row count
        success_msg = f"SUCCESS - Rows Loaded: {len(df_transformed)}"
        logging.info(success_msg)
        print(success_msg)
        
    except Exception as e:
        # Log FAILURE with error description
        failure_msg = f"FAILED - {str(e)}"
        logging.error(failure_msg)
        print(failure_msg)

if __name__ == "__main__":
    etl_pipeline()
