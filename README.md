# KPSS Nitelik Kodu Haritası

KPSS-2026/2 Tablo-3 (lisans) kadrolarını Türkiye haritasında gösteren tek sayfalık araç.

- Bölümünü (ad ya da bölüm kodu) gir; başvurabileceğin nitelik kodları otomatik eklenir. İstersen elle nitelik kodu da ekleyebilirsin.
- İller eşleşen kayıt sayısına göre renklenir. Bir ile tıklayınca o ildeki kadrolar kurum bazında açılır: kadro, ilçe, kontenjan, öğrenim şartı, kabul edilen bölüm kodları ve ek şartlar.
- "Hangi nitelik kodu daha avantajlı?" bölümü kodları, kontenjanın o koda başvurabilen bölüm sayısına oranına göre sıralar. Kaba bir gösterge; gerçek rekabet tercih eden aday sayısına ve puanlara bağlıdır.
- Seçimler URL'de tutulur (`index.html#b=3356&n=`), link paylaşılabilir.

`index.html` tek başına çalışır; veri dosyanın içine gömülüdür, internet bağlantısı gerekmez.

## Yeniden üretme

```sh
pip install pdfplumber
python3 extract.py   # ÖSYM PDF'lerini src/ altına indirir, data/*.json üretir
python3 build.py     # template.html + data/*.json -> index.html
```

## Kaynaklar

- ÖSYM, [KPSS-2026/2 Tercih Kılavuzu ve Tablolar](https://www.osym.gov.tr/kpss-20262-bazi-kamu-kurum-ve-kuruluslarinin-kadro-ve-pozisyonlarina-yerlestirme-yapmak-icin-tercih-kilavuzu-ve-tablolar): Tablo-3, Lisans Mezunları İçin Nitelik Kodları, Özel Koşullar, Mezun Olunan Lisans Programı
- İl sınırları: [alpers/Turkey-Maps-GeoJSON](https://github.com/alpers/Turkey-Maps-GeoJSON)

Resmî bir ÖSYM aracı değildir. Tercih yapmadan önce kılavuzun aslını kontrol edin.
