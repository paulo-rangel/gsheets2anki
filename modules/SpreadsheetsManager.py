import gspread
import os
import json
from dotenv import load_dotenv
from google import genai
from google.oauth2.service_account import Credentials
from AnkiConnect import _fetch_note_types, _fetch_deck_names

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


def SyncNoteTypesFromAnki():
    note_types = _fetch_note_types()
    
    note_type_worksheet = sh.worksheet("Settings info")
    note_type_cells = [[note_type] for note_type in note_types]
    empty_cells = [[''] for _ in range(99 - len(note_types))]
    all_cells = note_type_cells + empty_cells
    note_type_worksheet.update('A2:A100', all_cells)
    
    config_worksheet = sh.worksheet("Config")
    current_config_values = config_worksheet.get('C2:C100')
    updated_config_values = [
        [row[0]] if row and row[0] in note_types else ['']
        for row in (current_config_values + [[]] * (99 - len(current_config_values)))
    ]
    config_worksheet.update('C2:C100', updated_config_values)



def SyncDeckNamesFromAnki():
    available_decks = _fetch_deck_names()
    
    anki_info_sheet = sh.worksheet("Settings info")
    decks_cells = [[deck] for deck in available_decks]
    empty_cells = [[''] for _ in range(99 - len(available_decks))]
    all_cells = decks_cells + empty_cells
    anki_info_sheet.update('B2:B100', all_cells)
    
    config_worksheet = sh.worksheet("Config")
    current_config_values = config_worksheet.get('B2:B100')
    updated_config_values = [
        [row[0]] if row and row[0] in available_decks else ['']
        for row in (current_config_values + [[]] * (99 - len(current_config_values)))
    ]
    config_worksheet.update('B2:B100', updated_config_values)


def CleanInputs(row_indexes):
    worksheet = sh.worksheet("Input")
    all_values = worksheet.get_all_values()
    if len(all_values) <= 1:
        return

    header = all_values[0]
    
    filtered_rows = [
        row for idx, row in enumerate(all_values, start=1)
        if idx > 1 and idx not in row_indexes and any(cell.strip() for cell in row)
    ]

    
    num_cols = len(header)
    col_letter = chr(64 + num_cols) if num_cols <= 26 else 'Z'
    worksheet.batch_clear([f"A2:{col_letter}{len(all_values)}"])

    
    if filtered_rows:
        worksheet.update(f"A2:{col_letter}{len(filtered_rows) + 1}", filtered_rows)







def SyncGeminiModels():
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    models = client.models.list()
    available_models = [m.name.split('/')[-1] for m in models if 'generateContent' in m.supported_generation_methods]
    
    settings_sheet = sh.worksheet("Settings info")
    model_cells = [[m] for m in available_models]
    empty_cells = [[''] for _ in range(max(0, 99 - len(available_models)))]
    settings_sheet.update('C2:C100', model_cells + empty_cells)



SyncGeminiModels()
    
    
    








