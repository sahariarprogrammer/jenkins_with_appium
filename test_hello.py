import time

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait


devices = {
    1: {
        "udid": "5edaccb1",
        "appium_port": 4723,
        "system_port": 8201
    },
    2: {
        "udid": "6528cd0f",
        "appium_port": 4724,
        "system_port": 8202
    }
}


@pytest.mark.parametrize("device", [1, 2])
def test_launch_app(device):

    config = devices[device]

    options = UiAutomator2Options()

    options.platform_name = "Android"
    options.automation_name = "UiAutomator2"
    options.device_name = "Android"

    options.udid = config["udid"]
    options.system_port = config["system_port"]

    options.app_package = "io.appium.android.apis"
    options.app_activity = "io.appium.android.apis.ApiDemos"
    options.ignore_hidden_api_policy_error = True
    options.no_reset = True

    driver = webdriver.Remote(
        f"http://127.0.0.1:{config['appium_port']}",
        options=options
    )

    wait = WebDriverWait(driver, 10)

    print(
        f"Device {device} | "
        f"UDID: {config['udid']} | "
        f"Appium: {config['appium_port']} | "
        f"System: {config['system_port']}"
    )

    elements = driver.find_elements(
        AppiumBy.ID,
        "android:id/text1"
    )

    elements[3].click()

    time.sleep(5)

    driver.quit()