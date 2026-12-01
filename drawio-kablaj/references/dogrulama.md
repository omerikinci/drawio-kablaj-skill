# Doğrulama döngüsü

Geçici çıktılar repo dışındaki bir klasöre yazılır (`<tmp>`). Yer tutucuların anlamı için SKILL.md → Kurulum.

## 1. Derleme (yapısal kontroller)
```bash
python3 <skill>/scripts/derle.py <proje> --sadece <ad> [<ad2>] --cikis <tmp>
```
`check_terminals` her terminal için şunları kontrol eder:
- connectable olması;
- `portConstraint` tanımlı olması;
- tek bağlantı noktası olması ve bu noktanın o kenarda olması;
- grup sınırının içinde kalması;
- adının tekil olması;
- terminal kümesinin `pins` ile aynı olması;
- başka bir terminalle üst üste binmemesi.

Görünüş yüksekliğinin satıra sığdığı da assert ile kontrol edilir.

Bütün kütüphane için (draw.io gerekmez):
```bash
python3 <skill>/scripts/kontrol.py <kutuphane> [ilk] [son]
```

## 2. Görsel kontrol (zorunlu)
```bash
python3 <skill>/scripts/onizle.py <tmp>/<katalog> <tmp>/png [sayfa_no …]
```
`draw.io --page-index` **1 tabanlıdır**. PNG'yi aç ve şunlara bak:
- yazılar porta, hatta ya da birbirine biniyor mu;
- yazı kesiliyor mu;
- port gövdenin içinde mi;
- ön ve arka görünüş aynalı mı;
- pin 1 doğru yerde mi;
- ölçek görünüşler arasında tutarlı mı;
- sayfa altındaki not kaynak bağlantısına taşıyor mu.

Datasheet çizimiyle yan yana karşılaştır.

## 3. Gerçek sürükleme testi
```bash
<py> <skill>/scripts/qa.py <tmp>/<kutuphane> [ilk] [son] --baslat [--port 19240]
```
Test her şekli boş bir draw.io grafiğine koyar, sonra şunları kontrol eder:
- her terminalin fareyle bulunabildiğini;
- tek bağlantı noktası olduğunu ve noktanın doğru kenarda durduğunu;
- terminalden bir hedefe **fareyle kablo sürüklenip bağlanabildiğini**.

Önce portun ortasından, olmazsa bağlantı noktasından dener. Çıktı `toplam sürükleme N, hata 0` ile bitmelidir.

- `--baslat`, draw.io'yu geçici bir profille başlatır; hazır olana kadar bekler; test bitince ya da hata olunca draw.io'yu kapatır ve profili siler. Paralel çalışan her ajan **farklı** bir `--port` kullanmalıdır.
- `--sadece` ile verilen ya da `sira`'da yazan bir modül bulunamazsa `derle.py` hiçbir dosya yazmadan 1 koduyla çıkar.
- Test sürerken aynı makinede draw.io CLI dışa aktarma çalıştırma; çalıştırırsan tek tük sahte "SÜRÜKLEME BAŞARISIZ" çıkar.
- Test edilen dosyayı draw.io'da açık tutma. Dosya değişince pencere yeniden yüklenir ve CDP bağlantısı kopar.
- Tek bir hata görürsen o girdiyi tek başına tekrar çalıştır (`qa.py lib.xml 38 39`). Tekrar ediyorsa gerçek bir hatadır.

## 4. Teslim
Parça başına bildir:
- çizilen görünüşler ve her birinin bakış yönü;
- terminallerin sırası ve konumu;
- px/mm ölçeği;
- ana ölçüler ve kaynak URL'leri;
- pinout kaynağı;
- tahmin edilen ya da temsili değerler;
- `qa.py` sonuç satırı;
- PNG yolu.
