# Murrez — Reverse IP Lookup

RapidDNS API kullanarak bir IP adresi veya alan adının çözümlendiği IP üzerinde barındırılan diğer alan adlarını toplu şekilde bulan küçük bir Python aracı.

## Ne işe yarar?

- Girdi dosyasındaki her satır bir **alan adı** veya doğrudan **IPv4 adresi** olabilir.
- Alan adları DNS ile IP’ye çözülür, ardından o IP için **reverse IP** sorgusu yapılır.
- Bulunan alan adları tekrarsız olarak `reverse_YYYYMMDD_HHMMSS.txt` dosyasına yazılır.
- İşlemler **30 eşzamanlı iş parçacığı** ile hızlandırılır.

## Gereksinimler

- Python 3.7+
- `requests` kütüphanesi

```bash
pip install requests
```

## Kurulum

Depoyu klonlayın veya dosyaları indirip proje klasörüne girin, ardından:

```bash
pip install requests
```

## Kullanım

```bash
python murrez.py domainlist.txt
```

- `domainlist.txt`: Her satırda bir alan adı veya IP (UTF-8 metin dosyası).
- Hata ayıklama için: `python murrez.py domainlist.txt --debug` veya `-d`

Argüman verilmezse program kullanım bilgisini ve banner’ı gösterir.

## Çıktı

- Varsayılan çıktı dosyası adı: `reverse_20250424_153045.txt` gibi zaman damgalıdır.
- Her bulunan alan adı dosyada bir satırdır; `www.` öneki kaldırılarak normalize edilir.

## Güvenlik — API anahtarı

RapidDNS kullanımı için bir **API anahtarı** gerekir. Bu anahtarı **kaynak kodda veya GitHub’da düz metin olarak paylaşmayın**; depo herkese açıksa anahtarınızı çalıntı riskine sokarsınız.

Önerilen yaklaşım:

1. Kodda sabit anahtar yerine ortam değişkeni kullanın (ör. `RAPIDDNS_API_KEY`).
2. GitHub’a yüklemeden önce geçmişte anahtar commit’lendi ise RapidDNS panelinden **anahtarı iptal edip yenileyin**.
