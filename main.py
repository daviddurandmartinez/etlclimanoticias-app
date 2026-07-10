from prefect import flow
from database_connector import create_sqlalchemy_engine
from tasks.extract import extract
from tasks.transform import transform
from tasks.load import load

@flow
def main():
    data = extract()
    #print(f'extraidos {len(data)} registros')
    #print(data)

    data_transform = transform(data)
    #print(data_transform)
    #print(f'transformados {data_transform.shape[0]} registros')

    engine = create_sqlalchemy_engine()
    resultado = load(data_transform, engine)

    
if __name__ == "__main__":
    main()