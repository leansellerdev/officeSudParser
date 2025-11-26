import simplejson as json
import sqlite3
import pandas as pd

from settings import DB_PATH


class SQLiteDatabase:
    def __init__(self, file_name: str = DB_PATH) -> None:
        self.file_name = file_name
        self.conn = sqlite3.connect(self.file_name, check_same_thread=False)
        self.cursor = self.conn.cursor()

    def insert_case_id(self, case_id: str, iin: str) -> None:
        self.cursor.execute(
            """
            INSERT INTO cases_ids (case_id, iin)
            VALUES (?, ?) ON CONFLICT (case_id) DO NOTHING
            """, (case_id, iin,)
        )

        self.conn.commit()

    def select_case(self) -> tuple:
        self.cursor.execute(
            """
            SELECT * FROM cases_ids
            WHERE status = 0
            LIMIT 1
            """
        )

        result = self.cursor.fetchone()
        return result

    def update_case(self, id_case: int, parsed_data: list = None, alternate_case_id: str= None) -> None:
        self.cursor.execute(
            """
            UPDATE cases_ids
            SET status = 1,
                parsed_data = ?,
                alternate_case_id = ?
            WHERE id = ?
            """, (str(parsed_data), alternate_case_id, id_case)
        )

        self.conn.commit()


db = SQLiteDatabase()

data = db.cursor.execute(
    """
    select * from cases_ids where status = 1
    """
)

result = db.cursor.fetchall()
new_result = []

for row in result:
    iin = row[3]
    case_id = row[1]
    messages = row[4]


    norm_json1 = messages.replace("\"", "")
    norm_json = norm_json1.replace("'","\"")
    print(norm_json)
    norm_json = json.loads(norm_json)

    msgs_string = ''
    for msg in norm_json:
        msgs_string += f'{msg['message_time']} --- {msg["message"]}\n\n'

    msgs_string = msgs_string[:-2]

    new_result.append(
        {
            'иин': row[3],
            'номер иска': row[1],
            'альтернативный номер иска': row[-1],
            'сообщения': msgs_string,
        }
    )

df = pd.DataFrame(new_result)
df.to_excel('Судебные дела.xlsx', index=False)
print(df)


# [{'message_time': '08.04.2025 16:20', 'message': 'Иск отправлено'}, {'message_time': '08.04.2025 17:08', 'message': 'Районный суд № 2 Алмалинского района информирует Вас о том, что Ваше обращение через сервис "Исковое заявление" от 08.04.2025 года (участники ТОО "Микрофинансовая организация" СиСиЛоун.кз", КОЖЕНОВ И. М.) зарегистрировано №7520-25-3-1/8735. Контактный телефон: +7 (727) 333-11-60.Телеграм бот: https://t.me/smartsot_bot'}, {'message_time': '10.04.2025 19:54', 'message': 'Районный суд № 2 Алмалинского района по адресу город Алматы, улица Толе би, 267 информирует о том, что по делу в отношении КОЖЕНОВ И. М. направлено Приглашение. Судья – БОРАНБАЕВ Ә. Қ. Секретарь СЗ – АУМОЛДАЕВ Е. Б.,Телеграм-бот: https://t.me/SRS001_botТелеграм бот: https://t.me/smartsot_bot\nПриглашение.docx'}, {'message_time': '05.05.2025 15:24', 'message': 'Районный суд № 2 Алмалинского района по адресу город Алматы, улица Толе би, 267 информирует о том, что по делу № 7520-25-00-2/7768 в отношении КОЖЕНОВ И. М. вынесено решение первой инстанции (окончательное). Судья – САРСЕНОВА К. К. Секретарь СЗ – БАЙЖІГІТҰЛЫ Ж.Телеграм бот: https://t.me/smartsot_bot\nсисилоун к коженову.docx'}, {'message_time': '12.05.2025 10:12', 'message': 'Районный суд № 2 Алмалинского района информирует Вас о том, что по вашему заявлению от 08.04.2025 зарегистрированному под № 7520-25-3-1/8735 было направлено письмо. Ознакомиться с ним можно в разделе Судебного кабинета Отправка писем –> Полученные письма.Телеграм бот: https://t.me/smartsot_bot\nсисилоун к коженову.docx\nсопр.docx\nСопроводительное письмо.pdf'}]