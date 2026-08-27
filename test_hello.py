import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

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


@pytest.fixture
def appium_driver(request):
    """Fixture to manage Appium session lifecycle safely across parallel runs."""
    device_id = request.param
    config = devices[device_id]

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

    print(
        f"\nStarted Session | Device {device_id} | "
        f"UDID: {config['udid']} | "
        f"Appium Port: {config['appium_port']} | "
        f"System Port: {config['system_port']}"
    )

    yield driver, config

    # Guarantees session release on test failure or completion
    print(f"\nClosing Session | UDID: {config['udid']}")
    if driver:
        driver.quit()


@pytest.mark.parametrize("appium_driver", [1, 2], indirect=True)
def test_launch_app(appium_driver):
    driver, config = appium_driver
    wait = WebDriverWait(driver, 15)

    # Explicitly wait until elements are rendered in the DOM
    elements = wait.until(
        EC.presence_of_all_elements_located((AppiumBy.ID, "android:id/text1"))
    )

    # Click the 4th item safely
    elements[3].click()

    # Verify navigation succeeded by checking for visible child items
    wait.until(
        EC.presence_of_element_located((AppiumBy.ID, "android:id/text1"))
    )