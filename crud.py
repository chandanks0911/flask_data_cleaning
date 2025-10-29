from http.client import HTTPException
import pandas as pd
from sqlalchemy import inspect
from database import engine, SessionLocal
from cleaning import clean_column

def get_columns(table_name: str):
    inspector = inspect(engine)
    if table_name not in inspector.get_table_names():
        raise HTTPException(status_code=404, detail="Table not found")
    
    columns = [col["name"] for col in inspector.get_columns(table_name)]
    return {"table_name": table_name, "columns": columns}

def clean_and_update_table(request):
    session = SessionLocal()
    # df = pd.read_sql(f"SELECT * FROM {request["table_name"]}", engine)
    df = pd.read_sql("SELECT * FROM {}".format(request["table_name"]), engine)
    
    for col, col_type in request["columns_name"].items():
        df[col + "_cleaned"] = df[col].apply(lambda x: clean_column(x, col_type))
    
    df.to_sql(request["table_name"], con=engine, if_exists='replace', index=False)
    session.commit()
    session.close()
    return {"message": "Data cleaned and updated successfully"}
