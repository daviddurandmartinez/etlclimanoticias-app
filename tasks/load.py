import pandas as pd
from prefect import task
from prefect.cache_policies import NO_CACHE
from sqlalchemy import create_engine,text
from config import TARGET_TABLE, KEY_COLUMN

def generate_merge_query(df: pd.DataFrame, table_name: str, staging_table: str, key_columns_str: str) -> str:

    keys = [k.strip() for k in key_columns_str.split(',')]
    on_clause = " AND ".join([f"TARGET.[{k}] = SOURCE.[{k}]" for k in keys])
    
    update_cols = [col for col in df.columns if col not in keys]
    set_clauses = ", ".join([f"TARGET.[{col}] = SOURCE.[{col}]" for col in update_cols])
    
    columns_list = ", ".join([f"[{col}]" for col in df.columns])
    values_list = ", ".join([f"SOURCE.[{col}]" for col in df.columns])
    
    # IMPORTANTE: Se añade el esquema 'origen' explícitamente a la tabla SOURCE
    merge_sql = f"""
    MERGE INTO {table_name} AS TARGET
    USING origen.{staging_table} AS SOURCE 
    ON ({on_clause})
    WHEN MATCHED THEN
        UPDATE SET {set_clauses}
    WHEN NOT MATCHED BY TARGET THEN
        INSERT ({columns_list}) VALUES ({values_list});
    """
    return merge_sql

@task(cache_policy=NO_CACHE)
def load(data_df: pd.DataFrame, engine):

    if data_df.empty:
        return False, "El DataFrame está vacío."
         
    list_keys = [k.strip() for k in KEY_COLUMN.split(',')] # NUEVO: PASO DE DEDUPLICACIÓN Convertimos el string de KEY_COLUMN ("fecha, hora, ...") en una lista   
    data_df = data_df.drop_duplicates(subset=list_keys, keep='first') # Eliminamos duplicados basados en las llaves del MERGE
    staging_table_name = "stg_ocurrencias" 
    try:
        with engine.begin() as connection:
            # 1. Cargar a staging
            data_df.to_sql(

                name=staging_table_name, 
                con=connection, 
                if_exists='replace', 
                index=False,
                schema="origen"

            ) 
            
            # 2. Ejecutar MERGE
            merge_query = generate_merge_query(data_df, TARGET_TABLE, staging_table_name, KEY_COLUMN) 
            connection.execute(text(merge_query))
            
            # 3. Limpiar
            connection.execute(text(f"DROP TABLE origen.{staging_table_name}"))
            
            return True, "Datos sincronizados exitosamente en base de datos."
    except Exception as e:
        return False, f"Error durante el proceso: {e}"