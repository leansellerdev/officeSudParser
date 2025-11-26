import os
import subprocess

import fake_useragent
import undetected_chromedriver as uc
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.wait import WebDriverWait

from loguru import logger

from settings import DEBUG


class Browser:
    def __init__(self) -> None:
        self.logger = logger

        # self.options = self.__options()
        self.chrome_version = self.__get_chrome_version

    def options(self) -> uc.ChromeOptions:
        self.logger.debug("Setting options")
        options = uc.ChromeOptions()

        user_agent = fake_useragent.UserAgent().googlechrome

        prefs = {
            "download.default_directory": '',
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "plugins.always_open_pdf_externally": True
        }

        options.add_experimental_option("prefs", prefs)

        options.add_argument("--width=device-width")
        options.add_argument("--initial-scale=1")
        options.add_argument("--ignore-certificate-errors")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--disable-infobars")
        options.add_argument("--profile-directory=Default")
        options.add_argument("--disable-notifications")
        options.add_argument(f"--user-agent={user_agent}")

        options.set_capability(
            "goog:loggingPrefs",
            {"performance": "ALL"}
        )

        if not DEBUG:
            options.add_argument("--headless")  # Запуск в headless режиме
            options.add_argument("--no-sandbox")

        return options

    @property
    def __get_chrome_version(self) -> int:
        if os.name == 'nt':
            import winreg

            reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Google\Chrome\BLBeacon")
            version = winreg.QueryValueEx(reg_key, 'Version')[0]
        else:
            output = subprocess.check_output(["google-chrome", "--version"])
            try:
                version = output.decode("utf-8").split()[-1]
            except Exception as error:
                raise Exception(f"Ошибка при проверке версии браузера: {error}")

        self.logger.debug(f"Chrome version: {version}")
        return int(version.split(".")[0])

    @staticmethod
    def action_chain(driver: uc.Chrome) -> ActionChains:
        return ActionChains(driver)

    @staticmethod
    def wait(driver: uc.Chrome, wait_time: int) -> WebDriverWait:
        return WebDriverWait(driver, wait_time)
