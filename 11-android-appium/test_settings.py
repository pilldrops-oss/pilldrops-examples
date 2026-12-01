"""An ordinary Appium test. It runs inside the sandbox, next to the emulator."""
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy

opts = UiAutomator2Options()
opts.app_package = "com.android.settings"
opts.app_activity = ".Settings"

driver = webdriver.Remote("http://127.0.0.1:4723", options=opts)
driver.implicitly_wait(15)  # screens draw a moment after the app opens
try:
    driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Network")').click()
    driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("Internet")')
    driver.save_screenshot("screen.png")
    print("PASS: Settings → Network & internet")
finally:
    driver.quit()
