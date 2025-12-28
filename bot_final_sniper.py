from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import datetime
import time
import os

# --- KONFIGURASI TARGET ---
# Link checkout
url_target = "https://www.tokopedia.com/cart/checkout?t_id=1766930887604&t_st=6&t_pp=product_detail&t_efo=cart&t_ef=&t_sm=&t_spt=cart"

# --- PILIH METODE PEMBAYARAN ---
# gateway-BCAVA      = BCA Virtual Account
# gateway-MANDIRIVA  = Mandiri Virtual Account
TARGET_PAYMENT_ID = "gateway-MANDIRIVA" 

# --- SETTING WAKTU ---
jam_target = 21   # Jam
menit_target = 10 # Menit 
detik_target = 00 # Detik

# --- SETUP BROWSER ---
folder_project = os.getcwd()
folder_profil = os.path.join(folder_project, "profile_bot_tokped")

options = Options()
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option('useAutomationExtension', False)
options.add_experimental_option("detach", True) 
options.add_argument(f"user-data-dir={folder_profil}")

print("[1] Membuka Browser di Halaman Checkout...")
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
driver.get(url_target)

print("\n[PENTING] Pastikan barang SUDAH ada di keranjang dan metode pengiriman SUDAH dipilih.")

# --- FASE MENUNGGU ---
print(f"\n[2] Menunggu waktu refresh: {jam_target:02d}:{menit_target:02d}:{detik_target:02d}")

while True:
    now = datetime.datetime.now()
    if now.hour == jam_target and now.minute == menit_target and now.second >= detik_target:
        print(f"\n[3] WAKTU TIBA! ({now.strftime('%H:%M:%S.%f')}) REFRESH SEKARANG!!! ⚡")
        break
    
    sys_stdout_write = f"\rWaktu sekarang: {now.strftime('%H:%M:%S')} (Menunggu...)"
    import sys
    sys.stdout.write(sys_stdout_write)
    sys.stdout.flush()
    time.sleep(0.1) 

# --- FASE EKSEKUSI ---
try:
    # 1. Refresh Halaman Checkout
    print("\n[4] Refreshing halaman...")
    driver.refresh() 

    # 2. Handling Popup (Opsional)
    try:
        tombol_lanjut_popup = WebDriverWait(driver, 1).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Lanjut') or contains(text(), 'Oke') or contains(text(), 'Mengerti')]"))
        )
        tombol_lanjut_popup.click()
    except:
        pass 

    # 3. PILIH ULANG METODE PEMBAYARAN
    try:
        print(f"[AKSI] Memilih metode pembayaran: {TARGET_PAYMENT_ID}...")
        
        # Cari elemen ID Mandiri
        pilihan_pembayaran = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.ID, TARGET_PAYMENT_ID))
        )
        
        # Scroll & Klik Paksa
        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", pilihan_pembayaran)
        time.sleep(0.5) 
        driver.execute_script("arguments[0].click();", pilihan_pembayaran)
        
        print(f"[SUKSES] Klik dikirim ke {TARGET_PAYMENT_ID}.")
        
        # --- PERBAIKAN UTAMA DI SINI ---
        print("[WAIT] Memberi waktu 2 detik agar Tokopedia memproses perpindahan metode...")
        time.sleep(2) # Wajib ada agar pilihan Indomaret berubah jadi Mandiri dulu
        
    except Exception as e:
        print(f"[WARNING] Gagal pilih metode: {e}")

    # 4. KLIK BAYAR SEKARANG (FINAL)
    print("[5] Melakukan Eksekusi Final (Bayar)...")
    
    tombol_bayar_final = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "button[data-testid='btnSafChoosePayment']"))
    )
    
    driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", tombol_bayar_final)
    
    # Klik tombol bayar
    driver.execute_script("arguments[0].click();", tombol_bayar_final)
    
    print("\n[FINISH] ORDER TERKIRIM! ⚡")
    print("Segera cek HP untuk Kode Pembayaran.")
    
except Exception as e:
    print(f"\n[GAGAL] Error saat eksekusi: {e}")