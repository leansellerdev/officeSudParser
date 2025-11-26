import os

import pdfplumber
from pdfplumber.utils.exceptions import PdfminerException

from core.database import SQLiteDatabase
from settings import RESULTS_DIR

database = SQLiteDatabase()


def extract_text(file_name: str) -> list:
    with pdfplumber.open(file_name) as pdf:
        splitted_text = pdf.pages[0].extract_text().split('\n')

    return splitted_text


def extract_id(file_name: str) -> str:
    text = extract_text(file_name)
    case_id = text[2].replace('Уникальный номер: ', '')

    return case_id


def main() -> None:
    list_dirs = os.listdir(RESULTS_DIR)

    for folder in list_dirs:
        iin = folder.split('_')[0]
        pdf_file = os.path.join(RESULTS_DIR, folder + '/уведомление_об_отправке.pdf')

        try:
            case_id = extract_id(pdf_file)
            database.insert_case_id(case_id, iin)
        except PdfminerException:
            continue


if __name__ == '__main__':
    main()