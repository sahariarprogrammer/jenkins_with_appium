import time

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait


@pytest.mark.parametrize('server', [4723, 4724])
def test_launch_app(server):

    options = UiAutomator2Options()

    options.platform_name = "Android"
    options.automation_name = "UiAutomator2"
    options.device_name = "Android"
    options.app_package = "io.appium.android.apis"
    options.app_activity = "io.appium.android.apis.ApiDemos"
    options.ignore_hidden_api_policy_error = True
    options.no_reset = True

    driver = webdriver.Remote(
        f"http://127.0.0.1:{server}",
        options=options
    )

    wait = WebDriverWait(driver, 10)

    print(f"Running on Appium server {server}")

    elements = driver.find_elements(
        AppiumBy.ID,
        "android:id/text1"
    )

    elements[3].click()

    time.sleep(5)

    driver.quit()