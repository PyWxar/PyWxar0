import os
import sys
import socket
import threading
import urllib.request
import urllib.parse
import json
import hashlib
import time
import base64

# ANSI Renk Kodları (Gökkuşağı Spektrumu)
KIRMIZI = "\033[91m"
SARI = "\033[93m"
YEŞİL = "\033[92m"
TURKUAZ = "\033[96m"
MAVİ = "\033[94m"
MOR = "\033[95m"
BEYAZ = "\033[97m"
RESET = "\033[0m"

# Sadece "PyWxar" yazısı Mor olan sade komut satırı promptu
PROMPT = f"{MOR}PyWxar{RESET} 🌈 > "

def banner():
    # Mobil uyumlu, her satırı gökkuşağı renk geçişli PYWXAR ASCII Logosu
    print(f"{MOR}  ____ __   __ __      __ __  __   __   ____  {RESET}")
    print(f"{KIRMIZI} |  _ \\\\ \\ / / \\\\ \\    / / \\\\ \\/ /  /  \\ |  _ \\ {RESET}")
    print(f"{SARI} | |_) )\\\\ V /   \\\\ \\  / /   \\\\  /  / /\\ \\| |_) ){RESET}")
    print(f"{YEŞİL} |  __/  | |     \\\\ \\/ /    /  \\\\ / ____ \\\\  _ < {RESET}")
    print(f"{TURKUAZ} |_|     |_|      \\\\__/    /_/\\\\_\\\\_/    \\\\_\\\\_| \\\\_\\\\{RESET}")
    print(f"{MAVİ}=============================================={RESET}")
    print(f"{BEYAZ}       [ PYWXAR SEC-TERMINAL v1.4 ]           {RESET}")
    print(f"{MAVİ}=============================================={RESET}")
    print(f"{TURKUAZ}Eğitim Amaçlı Mobil Siber Güvenlik Konsolu{RESET}")
    print(f"Kullanılabilir komutlar için {YEŞİL}help{RESET} yazın.\n")

# 1. NMAP (Port Scanner)
def py_nmap(target, ports_range="1-1024"):
    print(f"\n{TURKUAZ}[*] {target} üzerinde Nmap taraması başlatılıyor...{RESET}")
    try:
        ip = socket.gethostbyname(target)
        print(f"{YEŞİL}[+] Hedef IP: {ip}{RESET}")
    except socket.gaierror:
        print(f"{KIRMIZI}[-] Hata: Geçersiz IP adresi veya Alan adı.{RESET}")
        return

    start_port, end_port = 1, 1024
    if "-" in ports_range:
        try:
            start_port, end_port = map(int, ports_range.split("-"))
        except ValueError:
            print(f"{KIRMIZI}[-] Geçersiz port aralığı formatı (Örn: 1-100){RESET}")
            return

    print(f"{TURKUAZ}[*] {start_port} - {end_port} arası portlar taranıyor...{RESET}")
    open_ports = []
    socket.setdefaulttimeout(0.5)
    
    for port in range(start_port, end_port + 1):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = s.connect_ex((ip, port))
        if result == 0:
            print(f"{YEŞİL}[+] Port {port} : AÇIK{RESET}")
            open_ports.append(port)
        s.close()
    print(f"\n{YEŞİL}[+] Tarama tamamlandı. Toplam {len(open_ports)} açık port bulundu.{RESET}")

# 2. NETCAT (nc clone)
def py_netcat(mode, host, port):
    port = int(port)
    if mode == "-l":
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.bind(("0.0.0.0", port))
        server.listen(1)
        print(f"{SARI}[*] {port} portu dinleniyor... Bağlantı bekleniyor...{RESET}")
        conn, addr = server.accept()
        print(f"{YEŞİL}[+] Bağlantı alındı! Kaynak: {addr[0]}:{addr[1]}{RESET}")
        
        def handle_recv():
            while True:
                try:
                    data = conn.recv(1024).decode('utf-8', errors='ignore')
                    if not data: break
                    print(f"\n{YEŞİL}[Gelen]: {data.strip()}{RESET}\n{PROMPT}", end="")
                except: break
        
        threading.Thread(target=handle_recv, daemon=True).start()
        while True:
            try:
                msg = input()
                if msg.lower() == "exit": break
                conn.send((msg + "\n").encode())
            except KeyboardInterrupt: break
        conn.close()
        server.close()
        print(f"\n{KIRMIZI}[-] Bağlantı sonlandırıldı.{RESET}")

    elif mode == "-c":
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            client.connect((host, port))
            print(f"{YEŞİL}[+] {host}:{port} adresine başarıyla bağlanıldı.{RESET}")
            
            def handle_recv():
                while True:
                    try:
                        data = client.recv(1024).decode('utf-8', errors='ignore')
                        if not data: break
                        print(f"\n{YEŞİL}[Sunucu]: {data.strip()}{RESET}\n{PROMPT}", end="")
                    except: break
            
            threading.Thread(target=handle_recv, daemon=True).start()
            while True:
                try:
                    msg = input()
                    if msg.lower() == "exit": break
                    client.send((msg + "\n").encode())
                except KeyboardInterrupt: break
            client.close()
        except Exception as e:
            print(f"{KIRMIZI}[-] Bağlantı hatası: {e}{RESET}")

# 3. DNSRECON (DNS Query Tool)
def py_dnsrecon(domain):
    print(f"\n{TURKUAZ}[*] {domain} için DNS kayıtları sorgulanıyor...{RESET}")
    record_types = ["A", "MX", "TXT", "NS", "AAAA"]
    for r_type in record_types:
        try:
            url = f"https://dns.google/resolve?name={domain}&type={r_type}"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response:
                data = json.loads(response.read().decode())
                if "Answer" in data:
                    for ans in data["Answer"]:
                        print(f"{YEŞİL}[+] [{r_type}] {ans['name']} -> {ans['data']}{RESET}")
                else:
                    print(f"{BEYAZ}[-] {r_type} kaydı bulunamadı.{RESET}")
        except Exception as e:
            print(f"{KIRMIZI}[-] {r_type} sorgusu başarısız oldu: {e}{RESET}")

# 4. SQLMAP (Simple SQL Injection Scanner)
def py_sqlmap(url):
    print(f"\n{TURKUAZ}[*] {url} SQL Injection açığı için test ediliyor...{RESET}")
    sql_errors = [
        "you have an error in your sql syntax",
        "warning: mysql_fetch_array()",
        "unclosed quotation mark after the character string",
        "quoted string not properly terminated",
        "postgresql query failed",
        "sqlite3.OperationalError"
    ]
    payloads = ["'", "''", '"', '""', " OR 1=1", " AND 1=1"]
    parsed_url = urllib.parse.urlparse(url)
    queries = urllib.parse.parse_qs(parsed_url.query)
    
    if not queries:
        print(f"{KIRMIZI}[-] SQLmap uyarısı: URL'de test edilecek parametre bulunamadı.{RESET}")
        return

    vulnerable = False
    for param in queries:
        for payload in payloads:
            test_queries = queries.copy()
            test_queries[param] = [queries[param][0] + payload]
            new_query = urllib.parse.urlencode(test_queries, doseq=True)
            test_url = parsed_url._replace(query=new_query).geturl()
            print(f"{SARI}[*] Deneniyor: {test_url}{RESET}")
            try:
                req = urllib.request.Request(test_url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=5) as resp:
                    html = resp.read().decode('utf-8', errors='ignore').lower()
                    for error in sql_errors:
                        if error in html:
                            print(f"{KIRMIZI}[!!!] SIZINTI BULUNDU! '{param}' parametresi SQL Injection'a karşı hassas olabilir!{RESET}")
                            vulnerable = True
                            break
            except Exception as e:
                error_msg = str(e).lower()
                for error in sql_errors:
                    if error in error_msg:
                        print(f"{KIRMIZI}[!!!] SIZINTI BULUNDU! '{param}' parametresi zafiyet barındırıyor olabilir.{RESET}")
                        vulnerable = True
                        break
            if vulnerable: break
        if vulnerable: break
    if not vulnerable:
        print(f"{YEŞİL}[+] SQL Injection zafiyeti tespit edilemedi.{RESET}")

# 5. HASHCAT & JOHN
def py_hash_cracker(tool_name, target_hash, hash_type, wordlist_path=None):
    print(f"\n{TURKUAZ}[*] {tool_name} başlatıldı...{RESET}")
    default_wordlist = ["123456", "password", "123456789", "admin", "guest", "qwerty", "security", "pywxar"]
    words = []
    if wordlist_path and os.path.exists(wordlist_path):
        try:
            with open(wordlist_path, 'r', encoding='utf-8', errors='ignore') as f:
                words = [line.strip() for line in f.readlines()]
        except: words = default_wordlist
    else: words = default_wordlist

    found = False
    start_time = time.time()
    for word in words:
        try:
            if hash_type.lower() == "md5": hashed = hashlib.md5(word.encode()).hexdigest()
            elif hash_type.lower() == "sha1": hashed = hashlib.sha1(word.encode()).hexdigest()
            elif hash_type.lower() == "sha256": hashed = hashlib.sha256(word.encode()).hexdigest()
            else: return
        except: return
        if hashed == target_hash:
            print(f"\n{YEŞİL}[+++] ŞİFRE KIRILDI! [+++]\nParola: {word}\nSüre: {time.time() - start_time:.4f} sn{RESET}")
            found = True
            break
    if not found: print(f"{KIRMIZI}[-] Şifre bulunamadı.{RESET}")

# 6. BANNER GRABBER
def py_banner_grab(target, port):
    print(f"\n{TURKUAZ}[*] {target}:{port} adresinden servis bilgisi (Banner) çekiliyor...{RESET}")
    try:
        ip = socket.gethostbyname(target)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(4.0)
        s.connect((ip, int(port)))
        s.sendall(b"HEAD / HTTP/1.1\r\nHost: " + target.encode() + b"\r\n\r\n")
        banner_data = s.recv(1024).decode('utf-8', errors='ignore').strip()
        s.close()
        if banner_data:
            print(f"{YEŞİL}[+] Servis Yanıtı Yakalandı:\n{BEYAZ}{banner_data}{RESET}")
        else:
            print(f"{SARI}[!] Port açık ancak servis otomatik bir kimlik bilgisi döndürmedi.{RESET}")
    except Exception as e:
        print(f"{KIRMIZI}[-] Banner çekilemedi. Hata: {e}{RESET}")

# 7. IP GEOLOCATION
def py_ipinfo(ip_or_domain):
    print(f"\n{TURKUAZ}[*] {ip_or_domain} için coğrafi konum analizi yapılıyor...{RESET}")
    try:
        target_ip = socket.gethostbyname(ip_or_domain) if ip_or_domain else ""
        url = f"http://ip-api.com/json/{target_ip}"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode())
            if data.get("status") == "success":
                print(f"{YEŞİL}[+] Hedef IP       : {data.get('query')}{RESET}")
                print(f"{YEŞİL}[+] Ülke           : {data.get('country')} ({data.get('countryCode')}){RESET}")
                print(f"{YEŞİL}[+] Şehir / Bölge  : {data.get('city')} / {data.get('regionName')}{RESET}")
                print(f"{YEŞİL}[+] Posta Kodu     : {data.get('zip')}{RESET}")
                print(f"{YEŞİL}[+] Koordinatlar   : {data.get('lat')} , {data.get('lon')}{RESET}")
                print(f"{YEŞİL}[+] İnternet Sağl. : {data.get('isp')}{RESET}")
            else: print(f"{KIRMIZI}[-] IP coğrafi bilgileri alınamadı.{RESET}")
    except Exception as e: print(f"{KIRMIZI}[-] Konum sorgusu başarısız oldu: {e}{RESET}")

# 8. HTTP HEADER CHECKER
def py_header_checker(url):
    print(f"\n{TURKUAZ}[*] {url} için HTTP Güvenlik Başlıkları analiz ediliyor...{RESET}")
    if not url.startswith("http://") and not url.startswith("https://"):
        url = "https://" + url
    security_headers = {
        "Strict-Transport-Security": "HSTS - Bağlantıyı zorunlu HTTPS yapar. Araya girme (MITM) saldırılarını engeller.",
        "Content-Security-Policy": "CSP - Sayfadaki zararlı kod çalıştırma (XSS) saldırılarını engeller.",
        "X-Frame-Options": "Clickjacking (Sahte arayüz/tıklama tuzakları) saldırılarını önler.",
        "X-Content-Type-Options": "MIME-Sniffing saldırılarını (dosya türü taklidini) engeller.",
        "Referrer-Policy": "Siteden ayrılan kullanıcının gizlilik/referans verilerini korur."
    }
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 siber-analiz v1.4'})
        with urllib.request.urlopen(req, timeout=5) as response:
            headers = response.headers
            print(f"{YEŞİL}[+] Sunucu Yazılım Tipi: {headers.get('Server', 'Gizlenmiş/Bilinmiyor')}{RESET}\n")
            for header, desc in security_headers.items():
                if header in headers or header.lower() in headers:
                    print(f"{YEŞİL}[+] [GÜVENLİ] {header} aktif!{RESET}\n    {BEYAZ}Görev: {desc}{RESET}")
                else:
                    print(f"{KIRMIZI}[-] [ZAFİYET] {header} EKSİK!{RESET}\n    {SARI}Risk: {desc}{RESET}")
    except Exception as e: print(f"{KIRMIZI}[-] Sunucuya bağlanılamadı. Hata: {e}{RESET}")

# 9. OSINT: SUBDOMAIN FINDER
def py_subfinder(domain):
    print(f"\n{TURKUAZ}[*] {domain} için Subdomain haritası çıkarılıyor...{RESET}")
    common_subs = ["www", "mail", "ftp", "admin", "blog", "shop", "dev", "test", "vpn", "cpanel", "api", "secure", "ns1", "ns2"]
    found_count = 0
    socket.setdefaulttimeout(0.6)
    for sub in common_subs:
        full_domain = f"{sub}.{domain}"
        try:
            ip = socket.gethostbyname(full_domain)
            print(f"{YEŞİL}[+] AKTİF SUBDOMAIN: {full_domain} -> [{ip}]{RESET}")
            found_count += 1
        except socket.gaierror: continue
    print(f"\n{YEŞİL}[+] OSINT Taraması Bitti. Toplam {found_count} aktif alt alan adı listelendi.{RESET}")

# 10. ADLİ BİLİŞİM: FILE HASH CHECKER
def py_filehash(file_path):
    print(f"\n{TURKUAZ}[*] {file_path} dosyası için dijital parmak izleri çıkarılıyor...{RESET}")
    if not os.path.exists(file_path) or os.path.isdir(file_path):
        print(f"{KIRMIZI}[-] Hata: Geçersiz dosya yolu!{RESET}"); return
    try:
        with open(file_path, "rb") as f: bytes_data = f.read()
        print(f"{YEŞİL}[+] MD5    : {BEYAZ}{hashlib.md5(bytes_data).hexdigest()}{RESET}")
        print(f"{YEŞİL}[+] SHA1   : {BEYAZ}{hashlib.sha1(bytes_data).hexdigest()}{RESET}")
        print(f"{YEŞİL}[+] SHA256 : {BEYAZ}{hashlib.sha256(bytes_data).hexdigest()}{RESET}")
    except Exception as e: print(f"{KIRMIZI}[-] Hata: {e}{RESET}")

# 11. YENİ KRİPTOGRAFİ: CYBERCHEF MINI (Encoder / Decoder Modülü)
def py_cyberchef(mode, enc_type, text):
    enc_type = enc_type.lower()
    
    if mode == "encode":
        print(f"\n{TURKUAZ}[*] Veri {enc_type.upper()} formatına şifreleniyor...{RESET}")
        try:
            if enc_type == "base64":
                res = base64.b64encode(text.encode('utf-8')).decode('utf-8')
            elif enc_type == "hex":
                res = text.encode('utf-8').hex()
            elif enc_type == "url":
                res = urllib.parse.quote(text)
            else:
                print(f"{KIRMIZI}[-] Geçersiz tip! Desteklenenler: base64, hex, url{RESET}"); return
            print(f"{YEŞİL}[+] Çıktı: {BEYAZ}{res}{RESET}")
        except Exception as e: print(f"{KIRMIZI}[-] Şifreleme Hatası: {e}{RESET}")
        
    elif mode == "decode":
        print(f"\n{TURKUAZ}[*] {enc_type.upper()} formatındaki şifreli veri çözülüyor...{RESET}")
        try:
            if enc_type == "base64":
                res = base64.b64decode(text.encode('utf-8')).decode('utf-8', errors='ignore')
            elif enc_type == "hex":
                res = bytes.fromhex(text).decode('utf-8', errors='ignore')
            elif enc_type == "url":
                res = urllib.parse.unquote(text)
            else:
                print(f"{KIRMIZI}[-] Geçersiz tip! Desteklenenler: base64, hex, url{RESET}"); return
            print(f"{YEŞİL}[+] Çözülen Metin: {BEYAZ}{res}{RESET}")
        except Exception as e: print(f"{KIRMIZI}[-] Veri çözülemedi. Girdiğiniz formatı kontrol edin! Hata: {e}{RESET}")

# ----------------- ANA TERMİNAL DÖNGÜSÜ -----------------
def main():
    banner()
    while True:
        try:
            cmd_input = input(PROMPT).strip()
            if not cmd_input: continue
            parts = cmd_input.split()
            cmd = parts[0].lower()
            
            if cmd in ["exit", "quit"]:
                print(f"{KIRMIZI}Terminal kapatılıyor. Güvende kalın!{RESET}"); break
            elif cmd == "clear":
                print("\n" * 50); banner()
            elif cmd == "help":
                # PyWxar Sadeleştirilmiş Yardım Menüsü
                print(f"\n{SARI}--- PYWXAR KULLANILABİLİR KOMUTLAR ---{RESET}")
                print(f"  {YEŞİL}encode / decode{RESET} <tip> <metin>  | Şifreleme/Çözme (base64, hex, url)")
                print(f"  {YEŞİL}subfinder{RESET} <domain>            | Sitenin alt alan adlarını (OSINT) bulur")
                print(f"  {YEŞİL}filehash{RESET} <dosya_yolu>         | Dosyanın MD5/SHA256 kimliğini çıkarır")
                print(f"  {YEŞİL}checkheader{RESET} <url>              | Sitenin güvenlik başlıklarını denetler")
                print(f"  {YEŞİL}nmap{RESET} <hedef> [port-araligi]   | Port taraması yapar (Örn: 1-1024)")
                print(f"  {YEŞİL}grab{RESET} <hedef> <port>            | Servis versiyon bilgisini (Banner) çeker")
                print(f"  {YEŞİL}ipinfo{RESET} <ip_veya_domain>       | Hedefin dünyadaki fiziksel yerini bulur")
                print(f"  {YEŞİL}myip{RESET}                          | Kendi açık IP adresini sorgular")
                print(f"  {YEŞİL}dnsrecon{RESET} <domain>             | Sitenin DNS kayıtlarını analiz eder")
                print(f"  {YEŞİL}sqlmap{RESET} <url>                  | SQL Injection açığı taraması yapar")
                print(f"  {YEŞİL}hashcat / john{RESET} <hash> <tip>   | Hash şifre kırıcı (md5, sha1, sha256)")
                print(f"  {YEŞİL}netcat{RESET} -l/-c <port/ip>        | Port dinler veya uzaktaki cihaza bağlanır")
                print(f"  {YEŞİL}clear{RESET}                         | Ekranı temizler")
                print(f"  {YEŞİL}exit{RESET}                          | Terminali sonlandırır\n")
                
            elif cmd in ["encode", "decode"]:
                if len(parts) < 3: print(f"{KIRMIZI}Kullanım: {cmd} <tip> <metin> (Örn: encode base64 siber123){RESET}")
                else:
                    text_data = " ".join(parts[2:])
                    py_cyberchef(cmd, parts[1], text_data)
            elif cmd == "subfinder":
                if len(parts) < 2: print(f"{KIRMIZI}Kullanım: subfinder <domain>{RESET}")
                else: py_subfinder(parts[1])
            elif cmd == "filehash":
                if len(parts) < 2: print(f"{KIRMIZI}Kullanım: filehash <dosya_yolu>{RESET}")
                else: py_filehash(parts[1])
            elif cmd == "checkheader":
                if len(parts) < 2: print(f"{KIRMIZI}Kullanım: checkheader <url>{RESET}")
                else: py_header_checker(parts[1])
            elif cmd == "myip": py_ipinfo("")
            elif cmd == "nmap":
                if len(parts) < 2: print(f"{KIRMIZI}Kullanım: nmap <hedef> [port-araligi]{RESET}")
                else: py_nmap(parts[1], parts[2] if len(parts) > 2 else "1-1024")
            elif cmd == "grab":
                if len(parts) < 3: print(f"{KIRMIZI}Kullanım: grab <hedef> <port>{RESET}")
                else: py_banner_grab(parts[1], parts[2])
            elif cmd == "ipinfo":
                if len(parts) < 2: print(f"{KIRMIZI}Kullanım: ipinfo <ip_veya_domain>{RESET}")
                else: py_ipinfo(parts[1])
            elif cmd == "dnsrecon":
                if len(parts) < 2: print(f"{KIRMIZI}Kullanım: dnsrecon <domain>{RESET}")
                else: py_dnsrecon(parts[1])
            elif cmd == "sqlmap":
                if len(parts) < 2: print(f"{KIRMIZI}Kullanım: sqlmap <url>{RESET}")
                else: py_sqlmap(parts[1])
            elif cmd in ["hashcat", "john"]:
                if len(parts) < 3: print(f"{KIRMIZI}Kullanım: {cmd} <hash> <tip>{RESET}")
                else: py_hash_cracker(cmd, parts[1], parts[2], parts[3] if len(parts) > 3 else None)
            elif cmd == "netcat":
                if len(parts) < 3: print(f"{KIRMIZI}Kullanım: netcat -l <port> VEYA netcat -c <ip> <port>{RESET}")
                else: py_netcat(parts[1], parts[2] if parts[1]=="-c" else None, parts[3] if parts[1]=="-c" else parts[2])
            else: print(f"{KIRMIZI}Komut bulunamadı: '{cmd_input}'. Yardım için 'help' yazın.{RESET}")
        except KeyboardInterrupt: print(f"\n{KIRMIZI}Araya girildi! Çıkmak için 'exit' yazın.{RESET}")
        except Exception as e: print(f"{KIRMIZI}Sistem Hatası: {e}{RESET}")

if __name__ == "__main__":
    main()

