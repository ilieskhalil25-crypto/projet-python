import pandas as pd
def charger_csv(chemin):



    df = pd.read_csv(chemin, encoding="utf-8")
    return df

if __name__ == "__main__":


    df = charger_csv("donnees.csv")
    print(df.head())