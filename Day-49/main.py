import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# ----------------  Configuration & Profile Setup ----------------

ACCOUNT_EMAIL = "student@test.com"  
ACCOUNT_PASSWORD = "password123"  
GYM_URL = "https://appbrewery.github.io/gym/"

chrome_options = webdriver.ChromeOptions()
chrome_options.add_experimental_option("detach", True)

user_data_dir = os.path.join(os.getcwd(), "chrome_profile")
chrome_options.add_argument(f"--user-data-dir={user_data_dir}")

driver = webdriver.Chrome(options=chrome_options)
driver.get(GYM_URL)

wait = WebDriverWait(driver, 5)

# ---------------- Automated Login ----------------
try:
    login_btn = wait.until(ec.element_to_be_clickable((By.ID, "login-button")))
    login_btn.click()

    email_input = wait.until(ec.presence_of_element_located((By.ID, "email-input")))
    email_input.clear()
    email_input.send_keys(ACCOUNT_EMAIL)

    password_input = driver.find_element(By.ID, "password-input")
    password_input.clear()
    password_input.send_keys(ACCOUNT_PASSWORD)

    submit_btn = driver.find_element(By.ID, "submit-button")
    submit_btn.click()


    wait.until(ec.presence_of_element_located((By.ID, "schedule-page")))
    print("🔓 Login Successful! Processing class schedule slots...")

except TimeoutException:
    print("❌ Critical Error: Login elements timed out while loading.")

# ---------------- Target & Book Classes ----------------

class_cards = driver.find_elements(By.CSS_SELECTOR, "div[id^='class-card-']")

for card in class_cards:
    try:
        day_group = card.find_element(By.開PATH, "./ancestor::div[contains(@id, 'day-group-')]") if False else card.find_element(By.XPATH, "./ancestor::div[contains(@id, 'day-group-')]")
        day_title = day_group.find_element(By.TAG_NAME, "h2").text

        if "Tue" in day_title or "Thu" in day_title:
            time_text = card.find_element(By.CSS_SELECTOR, "p[id^='class-time-']").text
            
            if "6:00 PM" in time_text:
                class_name = card.find_element(By.CSS_SELECTOR, "h3[id^='class-name-']").text
                button = card.find_element(By.CSS_SELECTOR, "button[id^='book-button-']")
                class_info = f"{class_name} on {day_title}"

                # Read text state BEFORE clicking to prevent stale element crashes
                button_state = button.text

                if button_state == "Booked":
                    print(f"✓ Already reserved: {class_info} ✨")
                elif button_state == "Waitlisted":
                    print(f"⏳ Already on queue list: {class_info} 📋")
                elif button_state == "Book Class":
                    button.click()
                    print(f"🔥 Successfully booked: {class_info}")
                elif button_state == "Join Waitlist":
                    button.click()
                    print(f"📋 Successfully joined queue list: {class_info} ⏳")
                    
    except NoSuchElementException:
        continue

# ----------------  Verify Selection State ----------------
print("\n--- Navigating to Verification Panel ---")
try:
    my_bookings_link = wait.until(ec.element_to_be_clickable((By.ID, "my-bookings-link")))
    my_bookings_link.click()
    
    wait.until(ec.presence_of_element_located((By.ID, "my-bookings-page")))
    all_cards = driver.find_elements(By.CSS_SELECTOR, "div[id*='card-']")
    
    print("\nActive Confirmed Schedules:")
    for card in all_cards:
        try:
            when_text = card.find_element(By.XPATH, ".//p[strong[text()='When:']]").text
            if ("Tue" in when_text or "Thu" in when_text) and "6:00 PM" in when_text:
                verified_name = card.find_element(By.TAG_NAME, "h3").text
                print(f"  🟢 Verified on Dashboard: {verified_name} ({when_text.replace('When:', '').strip()})")
        except NoSuchElementException:
            pass

except TimeoutException:
    print("❌ Verification panel layout timed out.")

input("\n🎯 Challenge Complete! Press Enter here to disconnect browser profiles...")