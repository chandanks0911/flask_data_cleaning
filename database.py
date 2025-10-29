from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,declarative_base
import configparser
import urllib.parse
import subprocess
import os
import importlib.util

Base = declarative_base()

config = configparser.ConfigParser()

base_dir = os.path.dirname(os.path.abspath(__file__))
config_path = os.path.join(base_dir, "config.ini")
config.read(config_path)

db_type = config.get('database', 'db_type', fallback='mysql').lower()
db_host = config.get('database', 'db_host', fallback='127.0.0.1')
db_name = config.get('database', 'db_name', fallback='')
db_user = config.get('database', 'db_user', fallback='root')
db_pwd = config.get('database', 'db_pwd', fallback='root')
db_port = config.get('database', 'db_port', fallback='3306')
db_schema = config.get('database', 'db_schema', fallback='')

db_drivers = {"mysql": "pymysql", "oracle": "oracledb", "postgresql": "psycopg2"}

if db_type in db_drivers:
    driver = db_drivers[db_type]

    if importlib.util.find_spec(driver):
        print(f"✅ {driver} is already installed.")
    else:
        subprocess.run(["pip", "install", driver], check=True)
        print(f"✅ Installed {driver} for {db_type}.")

    databaseUrl = f"{db_type}+{driver}://{db_user}:{urllib.parse.quote(db_pwd)}@{db_host}:{db_port}/{db_name}"

    if db_type == "postgresql" and db_schema:
        databaseUrl += f"?options=-csearch_path={db_schema}"

else:
    print(f"❌ Unsupported database type: {db_type}. Please use mysql, oracle, or postgresql.")

try:
    # Create the database engine
    engine = create_engine(databaseUrl)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    print("✅ Database connection established.")
except Exception as e:
    print(f"❌ Failed to establish database connection: {e}")

with engine.connect() as connection:
    Base.metadata.create_all(engine)