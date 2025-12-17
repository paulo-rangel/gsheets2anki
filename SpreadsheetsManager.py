import gspread
import os
import json
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials

load_dotenv()

scopes = json.loads(os.getenv("SCOPES"))
spreadsheet_id = os.getenv("SPREADSHEET_ID")
credentials_path = os.getenv("CREDENTIALS")

if not credentials_path:
    raise ValueError("CREDENTIALS path not found in .env")

if not spreadsheet_id:
    raise ValueError("SPREADSHEET_ID not found in .env")

credentials = Credentials.from_service_account_file(
    credentials_path,
    scopes=scopes
)

gc = gspread.authorize(credentials)
sh = gc.open_by_key(spreadsheet_id)


def GetCardsInputs():
    units_by_group = {}
    content_rows = filter(
        lambda row: row[2] != '',
        sh.worksheet("Input").get_all_values()[1:]
    )

    for index, row in enumerate(content_rows):
        units_by_group.setdefault(row[2], []).append({
            "rowIndex": index,
            "composingUnit": row[0],
            "tags": row[1].split(', ')
        })
    return units_by_group


def GetConfigPresets():
    def RowToConfigDict(row):
        return {
            "deckDestination": row[1],
            "noteType": row[2],
            "defaultTags": row[3].split(', '),
            "prompt": row[4],
            "ComposingUnitsPerBatch": row[5],
            "geminiModel": row[6],
        }

    content_rows = sh.worksheet("Config").get_all_values()[1:]
    return {
        row[0]: RowToConfigDict(row)
        for row in content_rows
        if '' not in [row[1], row[2], row[4], row[5], row[6]]
    }





    
    
    








