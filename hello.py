import csv
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import Select
from bs4 import BeautifulSoup

# Edge WebDriver setup
driver_path = r'C:\Users\Sajjad\Downloads\edgedriver_win64\msedgedriver.exe'  # Tera path
service = Service(executable_path=driver_path)
options = Options()
# options.add_argument('--headless')  # Comment out for debugging
options.add_argument('--disable-gpu')
driver = webdriver.Edge(service=service, options=options)

# URL (landing page)
url = 'https://www.avg-seco.admin.ch/WebVerzeichnis/ServletWebVerzeichnis'
driver.get(url)
time.sleep(5)

print("Page title after load: " + driver.title)

# Language selection
try:
    lang_button = driver.find_element(By.XPATH, "//a[contains(@href, 'DeutschKnopf_Click')]")
    lang_button.click()
    time.sleep(5)
    print("Language selected: Deutsch")
except:
    print("No language selection found or already set.")

# Click the directory link (fixed XPath for <a><h4>Private Arbeitsvermittlung und Personalverleih</h4></a>)
try:
    directory_link = driver.find_element(By.XPATH, "//a[.//h4[contains(text(), 'Betrieb suchen')]]")
    directory_link.click()
    time.sleep(5)
    print("Clicked directory link")
except:
    print("Directory link not found.")
    print("Current page source for debug: \n" + driver.page_source)
    driver.quit()
    exit()
# Switch to new tab
driver.switch_to.window(driver.window_handles[-1])
time.sleep(5)
print("Switched to new tab. Page title: " + driver.title)

# Submit search form
try:
    # Select the dropdown Betriebsbezeichnung (assuming name 'betriebsart' based on research, adjust if needed)
    dropdown = Select(driver.find_element(By.NAME, 'betriebsart'))  # If the name is 'betriebsbezeichnung', change to that
    dropdown.select_by_visible_text('Personalverleih')  # Adjust text if it's 'Verleih von Dienstleistungen' or exact match

    # Check all checkboxes for Qualifikationen and Branche
    checkboxes = driver.find_elements(By.CSS_SELECTOR, 'input[type="checkbox"]')
    for checkbox in checkboxes:
        if not checkbox.is_selected():
            checkbox.click()

    search_input = driver.find_element(By.NAME, 'firmenname')
    search_input.clear()
    search_input.send_keys('*')
    submit_button = driver.find_element(By.XPATH, "//input[@value='Suchen']")
    submit_button.click()
    time.sleep(5)
    print("Form submitted")
except:
    print("Form not found on directory page; inspect and adjust selectors.")
    print("Current page source for debug: \n" + driver.page_source)
    driver.quit()
    exit()

# Prepare CSV
with open('leads.csv', 'w', newline='', encoding='utf-8') as file:
    writer = csv.writer(file)
    writer.writerow(['Company Name', 'Address', 'Manager Name', 'Type', 'Industry', 'Other'])

    page_num = 1
    total_leads = 0
    while True:
        print(f"Scraping page {page_num}...")
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        rows = soup.find_all('tr')[1:]
        for row in rows:
            cols = row.find_all('td')
            if len(cols) >= 5:
                company = cols[0].text.strip()
                address = cols[1].text.strip()
                manager = cols[2].text.strip()
                biz_type = cols[3].text.strip()
                industry = cols[4].text.strip()
                other = ' '.join([col.text.strip() for col in cols[5:]])
                
                writer.writerow([company, address, manager, biz_type, industry, other])
                total_leads += 1
                
                if total_leads >= 10000:
                    print(f"Reached {total_leads} leads.")
                    driver.quit()
                    exit()

        try:
            next_button = driver.find_element(By.XPATH, "//a[contains(text(), 'Weiter')]")
            next_button.click()
            time.sleep(5)
            page_num += 1
        except:
            print(f"No more pages. Total leads scraped: {total_leads}")
            break

driver.quit()
print("Scraping complete. Data saved to leads.csv")