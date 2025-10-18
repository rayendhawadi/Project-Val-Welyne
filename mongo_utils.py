from pymongo import MongoClient
import datetime

# À modifier avec tes infos MongoDB Atlas
MONGO_URI = "mongodb+srv://<user>:<password>@cluster.mongodb.net/mydb?retryWrites=true&w=majority"
client = MongoClient(MONGO_URI)
db = client["valoSphereDB"]
historique = db["Historique"]

def save_valuation_history(nom, ticker, dcf_value, market_cap, utilisateur):
    historique.insert_one({
        "nom_entreprise": nom,
        "ticker": ticker,
        "valeur_estimee": dcf_value,
        "capitalisation": market_cap,
        "date_valorisation": datetime.datetime.utcnow(),
        "methode": "DCF",
        "utilisateur": utilisateur
    })
