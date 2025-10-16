from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.firefox.options import Options
from webdriver_manager.firefox import GeckoDriverManager
from bs4 import BeautifulSoup
import pandas as pd
import time

# ====== KONFIGURASI ======
VIDEO_URL = "https://www.youtube.com/watch?v=V1Pl8CzNzCw"  # Ganti dengan URL video YouTube kamu
MAX_COMMENTS = 1000  # Jumlah maksimal komentar yang diambil
OUTPUT_FILE = "youtube_comments.csv"  # File output

# ====== SETUP SELENIUM ======
options = Options()
# options.add_argument("--headless")  # hilangkan jika ingin melihat browser terbuka
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
driver = webdriver.Firefox(service=FirefoxService(GeckoDriverManager().install()), options=options)

print("🚀 Membuka YouTube...")
driver.get(VIDEO_URL)
time.sleep(5)

# Scroll untuk memunculkan bagian komentar
driver.execute_script("window.scrollTo(0, 600);")
time.sleep(3)

# Tunggu sampai komentar dimuat
print("🕐 Memuat komentar...")
last_height = driver.execute_script("return document.documentElement.scrollHeight")
scroll_count = 0
start_time = time.time()

while True:
    driver.execute_script("window.scrollTo(0, document.documentElement.scrollHeight);")
    time.sleep(2)
    new_height = driver.execute_script("return document.documentElement.scrollHeight")

    # keluar dari loop kalau sudah berhenti bertambah
    if new_height == last_height:
        scroll_count += 1
    else:
        scroll_count = 0
        last_height = new_height

    if scroll_count > 5 or (time.time() - start_time > 240):
        break  # berhenti setelah scroll tidak menambah komentar lagi atau timeout

print("✅ Selesai scroll, mulai parsing komentar...")

# ====== PARSING HTML ======
soup = BeautifulSoup(driver.page_source, "html.parser")
driver.quit()

# ambil semua komentar
comment_elements = soup.select("#content #content-text")
author_elements = soup.select("#author-text span")

comments = []
for author, comment in zip(author_elements, comment_elements):
    comments.append({
        "Author": author.text.strip(),
        "Comment": comment.text.strip()
    })
    if len(comments) >= MAX_COMMENTS:
        break

# ====== SIMPAN KE CSV ======
df = pd.DataFrame(comments)
df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')

print(f"💾 Berhasil menyimpan {len(df)} komentar ke '{OUTPUT_FILE}'")
