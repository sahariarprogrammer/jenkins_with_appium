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

    # Different UiAutomator2 system port for each device
    if server == 4723:
        options.system_port = 8201
    else:
        options.system_port = 8202

    driver = webdriver.Remote(
        f"http://127.0.0.1:{server}",
        options=options
    )

    elements = driver.find_elements(
        AppiumBy.ID,
        "android:id/text1"
    )

    elements[3].click()

    time.sleep(5)

    driver.quit()