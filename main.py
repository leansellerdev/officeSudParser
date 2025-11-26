import sys
import traceback

import loguru
import undetected_chromedriver as uc

from core.browser.parser import OfficeSud
from core.database import SQLiteDatabase
from core.models import CaseData


class Main(OfficeSud):
    def __init__(self) -> None:
        super().__init__()
        self.database = SQLiteDatabase()
        self.driver = None

    def init_driver(self) -> uc.Chrome:
        driver = uc.Chrome(
            version_main=self.chrome_version,
            # options=self.options()
        )
        return driver

    def start(self) -> None:
        self.driver = self.init_driver()

        self.logger.info("Логинимся на сайте")
        self.login_via_key()

        try:
            while True:
                case = self.database.select_case()
                if not case:
                    sys.exit()
                case_data = CaseData()

                id_case = case[0]
                case_data.case_id = case[1]
                case_data.iin = case[3]

                self.driver.get(self._MY_CASES_PAGE)

                alternate_case_id, messages = self.parse(case_data.case_id)
                case_data.alternate_case_id = alternate_case_id
                case_data.parsed_data = messages

                self.logger.info(f'Другой ID дела: {alternate_case_id}')

                self.logger.info('Вносим изменения в БД')
                self.database.update_case(id_case, case_data.parsed_data, case_data.alternate_case_id)
        except Exception:
            exc = traceback.format_exc()
            loguru.logger.exception(exc)
            self.driver.quit()
            return


if __name__ == '__main__':
    try:
        main = Main()
        while True:
            main.start()
    except (KeyboardInterrupt, SystemExit):
        loguru.logger.error('Interrupted!')
