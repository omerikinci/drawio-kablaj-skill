# Port kuralları

## Neden
draw.io'nun dik açılı (orthogonal) kablo yönlendiricisi, kablonun bağlandığı noktaya ve `portConstraint` yönüne bakar.

Bağlantı noktası pinin **ortasında** ve gövdenin **içinde** olursa, kablo o noktadan çıkıp çizimin üstünden geçer ve çoğu zaman geri katlanır. Bu hata gerçek kullanımda görüldü: LRS-50-24'te FG ile −V arasındaki kablo terminal bloğunun üstünden geçiyordu.

## Kurallar
1. Her terminal görünür bir `port()` dairesidir ve **parçanın bütün gövdesinin dışında** durur. Ana kart, modül kartı, trimpot gibi her şey gövdeye dahildir. Daireyi gerçek pine `lead()` ile bağla.
2. Port tek bir bağlantı noktasına sahiptir ve bu nokta **çıkış yönündeki dış kenarda**dır: `points=[[0,0.5,0]]` (west), `[[1,0.5,0]]` (east), `[[0.5,0,0]]` (north), `[[0.5,1,0]]` (south). `port()` bunu kendiliğinden yapar.
3. Aynı kenardaki portlar aynı yöne bakar. Merkezleri arasında **en az 20 px**, tercihen 24–28 px olur.
4. Sık aralıklı pinleri (2,54 mm, 2,00 mm vb.) **sırayı bozmadan** dağıt:
   - Pinler ile port sırası arasında iki kırılma çizgisi kullan: `knee_near` ve `knee_far`.
   - İki sıralı dizi arasındaki doğrusal dağılım kesişmesizdir.
   - Pin sırası ile port sırası aynı yönde olmalı.
5. Etiketi portun **gövde tarafına** koy. Kablo porttan dışarı çekilince yazının üstünden geçmez.
6. Terminaller üst üste binmez ve grubun `(0,0)-(w,h)` sınırının içinde kalır. `derle.py` bunu assert ile kontrol eder.
7. Sembol bacakları `stub()` ile çizilir: 22×3 px, bağlantı noktası dış uçta.
8. Terminal adları parça üzerindeki baskıyla ya da datasheet ile birebir aynıdır. Elektriksel olmayan montaj tırnaklarına port konmaz.

## Bilinen sınırlama
Eşleşme yüzünde (üst görünüş) kontaklar gövdenin içindedir, bu yüzden pinden porta giden kısa hat gövde kenarını geçmek zorundadır. Bu kabul edilir: bağlanan kablo yine dışarıdaki porttan çıkar.

Bir görünüşte kablo yine de gövdenin üstünden geçmek zorunda kalıyorsa (ör. iki sıralı anahtarın A ve B sıraları arası), bunu `note` alanına yaz. Kullanıcı kablonun orta segmentini elle kenara çekebilir.
