import time

import loguru
from selenium.webdriver.common.by import By
from selenium.common import NoSuchElementException, NoSuchAttributeException
from selenium.webdriver.support import expected_conditions as ec

from core.browser.browser import Browser
from core.database import SQLiteDatabase
from core.utils.desktop import NCALayer


class OfficeSud(Browser):

    def __init__(self):
        super().__init__()
        self.logger = loguru.logger

        self._BASE_URL = 'https://office.sud.kz/new/'
        self._SUD_URL = self._BASE_URL + 'index.xhtml'
        self._MY_CASES_PAGE = self._BASE_URL + '/form/cases/mycases.xhtml'

        self.nca_layer = NCALayer()
        self.database = SQLiteDatabase()

        self.driver = None

    def scroll_down(self) -> None:
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight)")

    def _get_url(self) -> None:
        self.logger.info("Заходим на сайт")
        self.driver.maximize_window()
        self.driver.set_page_load_timeout(120)
        self.driver.get(self._SUD_URL)

    def _change_language(self, lang: str = 'rus') -> None:
        language_changed = False

        if lang == 'rus':
            language = 'русский'
            self.logger.info("Меняем язык отображения на русский")

            button = self.driver.find_element(By.CSS_SELECTOR,
                                              '[onclick="selectLanguageRu(window.location); return false;"]')
        else:
            language = 'казахский'
            self.logger.info("Меняем язык отображения на казахский")

            button = self.driver.find_element(By.CSS_SELECTOR,
                                              '[onclick="selectLanguageKk(window.location); return false;"]')
        while not language_changed:
            try:
                button.click()
            except NoSuchElementException:
                pass
            else:
                try:
                    button.get_attribute('class')
                except NoSuchAttributeException:
                    pass
                else:
                    language_changed = True

        self.logger.info(f"Язык изменен на {language}")

    def __select_eds(self) -> None:
        tab_eds = self.driver.find_element(By.ID, 'tab-eds')
        tab_eds.click()

        select_button = self.wait(self.driver, 60).until(
            ec.presence_of_element_located((By.CSS_SELECTOR,
                                           '[onclick="showLoader(); selectSignType(); return false;"]'))
        )

        select_button.click()
        time.sleep(2)

    def login_via_key(self) -> None:
        self.nca_layer.start()

        self._get_url()
        self._change_language()

        time.sleep(3)

        self.__select_eds()

        self.nca_layer.choose_key()

        self.wait(self.driver, 60).until(
            ec.presence_of_element_located(
                (By.CSS_SELECTOR, '[href="/new/form/send/index.xhtml"]')
            )
        )

    def search_case(self, case_id: str) -> str:
        case_id_input = self.wait(self.driver, 15).until(
            ec.presence_of_element_located(
                (By.XPATH, "//input[contains(@name, 'requestNumber')]")
            )
        )
        case_id_input.clear()
        time.sleep(1)
        case_id_input.send_keys(case_id)

        find_input = self.driver.find_element(By.XPATH, "//input[contains(@value, 'Найти')]")
        find_input.click()
        time.sleep(2)

        case_container = self.wait(self.driver, 60).until(
            ec.element_to_be_clickable(
                (By.XPATH, "//div[contains(@class, 'case-item-container')]")
            )
        )
        alternate_case_id = self.driver.find_elements(By.XPATH, '//h3')[-1].text

        time.sleep(2)

        while self.driver.current_url == self._MY_CASES_PAGE:
            case_container = self.wait(self.driver, 60).until(
                ec.element_to_be_clickable(
                    (By.XPATH, "//div[contains(@class, 'case-item-container')]")
                )
            )
            case_container.click()
            time.sleep(2)

        return alternate_case_id

    def parse_case(self) -> list:
        messages = []

        self.wait(self.driver, 30).until(
            ec.presence_of_element_located(
                (By.XPATH, "//div[contains(@id, 'collapseDynamicReview')]")
            )
        )

        message_times = self.driver.find_elements(
            By.XPATH, "//div[contains(@style, 'font-weight: bold; position: absolute;')]"
        )
        message_texts = self.driver.find_elements(By.XPATH, "//div[contains(@style, 'margin-left: 150px;')]")

        for i, message in enumerate(message_texts):

            messages.append({
                'message_time': message_times[i].text,
                'message': message.text,
            })

        return messages

    def parse(self, case_id: str) -> tuple:
        self.logger.info(f'Ищем дело №{case_id}')
        alternate_case_id = self.search_case(case_id)

        time.sleep(2)
        messages = self.parse_case()

        return alternate_case_id, messages
