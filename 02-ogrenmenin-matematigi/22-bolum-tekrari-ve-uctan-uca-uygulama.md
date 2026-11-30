# Ders 22 — Bölüm tekrarı ve uçtan uca uygulama

[Bölüm girişine dön](README.md) · [Yol haritası](../ROADMAP.md)

Bu dersle **02 — Öğrenmenin matematiği bölümünün içerikleri tamamlanıyor.** Önceki derslerde ayrı ayrı kurduğumuz parçaları, aynı veri üzerinde çalışan tek bir uygulamada birleştireceğiz.

**Ana soru:** Bir sensörün ölçümlerinden tahmin yapan modeli nasıl eğitir, seçer ve daha önce kullanmadığı veride değerlendiririz?

Sonunda yalnızca bir denklemimiz olmayacak. Verinin hangi kısmının hangi kararda kullanıldığını, ölçekleme değerlerinin nereden geldiğini ve raporlanan hatanın ne anlama geldiğini de açıklayabileceğiz.

## 1. Bölüm boyunca hangi parçaları öğrendik?

| Ders | Bu uygulamadaki karşılığı |
|---|---|
| [13 — Fonksiyon öğrenmek](13-veriden-fonksiyon-ogrenmek.md) | Ölçümlerden yeni girişlerde kullanılabilecek bir ilişki kurmak. |
| [14 — Doğrusal regresyon](14-dogrusal-regresyon.md) | Girdi ile çıktı arasındaki ilişki için doğrusal bir model ailesi seçmek. |
| [15 — Kayıp fonksiyonu](15-kayip-fonksiyonu.md) | Hataları MSE, MAE ve RMSE ile sayısallaştırmak. |
| [16 — Gradyan inişi](16-gradyan-inisi.md) | Parametrelerin bir amaç fonksiyonunu küçülterek öğrenildiğini anlamak. |
| [17 — Genelleme](17-genelleme-ve-overfitting.md) | Eğitim, doğrulama ve test rollerini ayırmak. |
| [18 — Çok girdili regresyon](18-cok-girdili-regresyon-ve-matrisler.md) | Gerilim ve sıcaklık bilgisini birlikte kullanmak. |
| [19 — En küçük kareler](19-matrislerle-en-kucuk-kareler.md) | Cezasız doğrusal modeli bir karşılaştırma adayı olarak eğitmek. |
| [20 — Ölçekleme ve düzenlileştirme](20-olcekleme-ve-duzenlilestirme.md) | Standardizasyonu eğitimde öğrenmek; Ridge ve Lasso adaylarını karşılaştırmak. |
| [21 — Olasılıksal yorum](21-olasiliksal-yorum-ve-belirsizlik.md) | Ölçüm gürültüsünü, nokta tahminini ve belirsizliği birbirinden ayırmak. |

Burada her modeli aynı gradyan inişi koduyla çözmeyeceğiz. Kütüphane, modele uygun sayısal çözümü kullanacak. Ders 16'nın temel fikri yine geçerli: seçtiğimiz amaç fonksiyonu, hangi parametrelerin iyi kabul edildiğini belirler. Çözüm algoritması ile öğrenme probleminin tanımı farklı şeylerdir.

## 2. Problem: iki girdiden basınç tahmini

Bir basınç sensörünün gerilim çıktısını ve ortam sıcaklığını biliyoruz. Eğitim sırasında ayrıca bir referans cihazdan basınç ölçümü alabiliyoruz. Amaç, daha sonra yalnızca iki girdiyi kullanarak referans basıncı tahmin etmek.

| Sembol | Anlamı | Birim |
|---|---|---|
| $x_1$ | Sensör gerilimi | V |
| $x_2=T-20$ | Sıcaklığın 20 °C referansına göre farkı | °C farkı |
| $y$ | Referans cihazın basınç ölçümü, yani hedef | kPa |
| $\hat y$ | Modelin basınç tahmini | kPa |

Örneğin ortam 30 °C ise ikinci girdimiz $x_2=30-20=10$ olur. Kodda sıcaklığın kendisi yerine bu fark saklanır. Eğitim ve kullanım sırasında aynı tanımı korumalıyız.

Doğrusal modelimiz:

$$\hat y=w_1x_1+w_2x_2+b.$$

$w_1$ gerilimin katsayısı, $w_2$ sıcaklık farkının katsayısı, $b$ sabit terimdir. Üçü de eğitim verisinden bulunur. Çıktı sürekli bir sayı olduğu için bu bir **regresyon** problemidir.

### Bu dersin verisi nasıl hazırlandı?

[CSV dosyası](data/22-sensor.csv), gerçek bir cihaz deneyi yerine **sentetik**, yani yapay olarak üretilmiş 32 ölçüm içerir. Oluştururken kullanılan ilişki:

$$y=20x_1+0{,}4x_2+10+\varepsilon,\qquad
\varepsilon\sim\mathcal N(0,3^2).$$

$\varepsilon$, sıfır ortalamalı ve standart sapması 3 kPa olan normal dağılımlı gürültüdür. Gerilimler 1–3 V, sıcaklık farkları 0–20 °C aralığından birbirinden bağımsız seçilmiştir. NumPy'nin rastgele sayı üretecinde başlangıç değeri 22 kullanılmıştır; çalıştırılabilir uygulama yeni veri üretmek yerine sabit CSV'yi okur.

Buradaki 20, 0,4 ve 10 sayılarını veriyi hazırlayan kişi biliyor. **Eğitim kodu bu sayıları kullanmaz.** Gerçek bir sensörde de doğru katsayıları önceden biliyor olmayız. Bu küçük örnekte bilmemiz, öğrenilen ilişkinin neden yaklaşık olduğunu tartışmamızı kolaylaştırır.

## 3. Önce veri rollerini ayırıyoruz

CSV'deki `split` sütunu her satırın rolünü önceden belirtir:

| Alt küme | Örnek sayısı | Kullanıldığı karar |
|---|---:|---|
| Eğitim | 16 | Ölçekleme değerleri ve model parametreleri |
| Doğrulama | 8 | Önceden belirlenmiş adaylar arasından seçim |
| Test | 8 | Seçim bittikten sonra son değerlendirme |

Bu oranlar genel bir kural değildir; küçük bir ders örneğinde hesapları izleyebilmek için seçilmiştir. Özellikle sekiz test örneği güçlü bir başarı iddiası için azdır.

Eğitimde yalnızca tahmin katsayıları öğrenilmez. Standardizasyonun ortalamaları ve ölçekleri de veriden öğrenilen değerlerdir. Bu yüzden önce ayrım yapılır, sonra eğitim satırlarından dönüşüm hesaplanır.

Bu veride bağımsız ölçümler varsayıyoruz. Gerçek bir cihazın art arda kaydedilmiş zaman serisinde komşu satırları rastgele ayırmak, birbirine çok benzeyen ölçümlerin her kümeye dağılmasına yol açabilir. Böyle bir durumda zaman, deney veya cihaz temelinde ayrım yapmak gerekebilir; veri ayrımı, modelin kullanılacağı koşulu temsil etmelidir.

**Testin rolü karar vermek değil, verilmiş kararı değerlendirmektir.** Test sonucunu gördükten sonra adayları değiştirirsek aynı test kümesi artık bağımsız bir son kontrol işlevi görmez.

## 4. İlk karşılaştırma: hiçbir girdiyi kullanmasak?

Önce her giriş için eğitim hedeflerinin ortalamasını döndüren bir model kuruyoruz:

$$\hat y_{\mathrm{sabit}}=\bar y_{\mathrm{eğitim}}\approx54{,}2009\ \mathrm{kPa}.$$

Burada $\bar y_{\mathrm{eğitim}}$, 16 eğitim hedefinin toplamının 16'ya bölünmesidir. Bu basit karşılaştırma modeline **baseline** denir.

Bir modelin hata değerini tek başına görmek yeterli değildir. Örneğin 4 kPa hata, problemi bilmeden iyi veya kötü sayılamaz. Baseline, girdileri kullanmanın bu örnekte ne kazandırdığını görmemize yardım eder. Gerçek uygulamada ayrıca kabul edilebilir hata sınırı ve fiziksel bir kalibrasyon modeli gibi karşılaştırmalar gerekir.

## 5. Ölçekleme ve model tek bir tahmin zinciri

Her özellik için standardizasyon:

$$z_j=\frac{x_j-\mu_j}{s_j},\qquad j\in\{1,2\}.$$

$j$ özellik indeksidir. $\mu_j$ ilgili özelliğin eğitim ortalaması, $s_j$ eğitim ölçeği, $z_j$ dönüştürülmüş girdidir. Burada `StandardScaler`, standart sapmayı hesaplarken kare sapmaların toplamını eğitim örneği sayısına böler.

Bu dosyadaki eğitim verisinden bulunan değerler:

| Özellik | $\mu_j$ | $s_j$ |
|---|---:|---:|
| Gerilim | 1,940965 V | 0,587383 V |
| Sıcaklık farkı | 9,728617 °C | 4,780280 °C |

Doğrulama, test ve yeni bir ölçüm için **aynı değerler** kullanılır. Her yeni kümenin ortalamasını hesaplamak, modelin alıştığı koordinat sistemini değiştirir ve değerlendirmeye veri sızıntısı taşır.

Kod bunu bir `Pipeline` içinde tutar:

```python
model = make_pipeline(StandardScaler(), Lasso(alpha=0.1))
model.fit(X_train, y_train)
prediction = model.predict(X_val)
```

`fit`, ölçeklemeyi eğitimden öğrenir ve ardından dönüştürülmüş eğitim girdileriyle modeli eğitir. `predict`, saklanmış dönüşümü uygular ve tahmin üretir. Burada `X_train` satırları örnek, iki sütunu özellik olan matristir; `y_train` aynı satırların hedef vektörüdür. Gerçek uygulamadaki adaylar ve çözüm toleransları [tam kodda](code/22-sensor-uygulamasi.py) bulunur.

## 6. Hangi adayları karşılaştıracağız?

Test sonuçlarına bakmadan aday listemizi belirliyoruz: sabit ortalama, en küçük kareler, üç Ridge ayarı ve bir Lasso ayarı. Bu küçük liste, bütün olası modellerin kapsamlı araması değildir.

Ölçeklenmiş model $\hat y_i=v_1z_{i1}+v_2z_{i2}+c$ olsun. $i$ örnek indeksidir; $v_1,v_2$ ölçeklenmiş katsayılar, $c$ sabit terim, $n=16$ eğitim örneği sayısıdır. Ders 20 ile aynı tanımları kullanıyoruz:

$$J_{\mathrm{Ridge}}=\frac{1}{2n}\sum_{i=1}^{n}(\hat y_i-y_i)^2
+\frac{\lambda}{2}(v_1^2+v_2^2),$$

$$J_{\mathrm{Lasso}}=\frac{1}{2n}\sum_{i=1}^{n}(\hat y_i-y_i)^2
+\lambda(|v_1|+|v_2|).$$

$\lambda$ cezanın gücüdür; gradyan inişindeki öğrenme oranı değildir. Sabit terim $c$ cezalandırılmaz. Kütüphanenin amaç fonksiyonuyla bu tanımları eşleştirdiğimizde Ridge için `alpha=n*lambda`, Lasso için `alpha=lambda` kullanılır. Aynı sayısal `alpha`, iki yöntemde bizim tanımımızla aynı $\lambda$ anlamına gelmez.

Seçim ölçütümüz **doğrulama MSE'sinin en küçük olmasıdır**. Eğitimde ceza içeren amaç fonksiyonu kullanılsa da tabloda raporlanan MSE yalnızca tahmin hatasıdır; ceza terimini içermez.

| Aday | Eğitim MSE (kPa²) | Doğrulama MSE (kPa²) |
|---|---:|---:|
| Sabit ortalama | 141,4672 | 185,7148 |
| En küçük kareler | 10,9923 | 10,5381 |
| Ridge, $\lambda=0{,}01$ | 11,0075 | 10,4882 |
| Ridge, $\lambda=0{,}1$ | 12,2472 | 11,5431 |
| Ridge, $\lambda=1$ | 45,9584 | 54,2703 |
| **Lasso, $\lambda=0{,}1$** | **11,0161** | **10,2869** |

![Eğitim ve doğrulama MSE değerleriyle aday karşılaştırması](assets/22-aday-karsilastirma.svg)

Yatay eksen adayları, düşey eksen MSE'yi gösterir. **Düşey eksen logaritmiktir:** 10'dan 100'e geçiş on kat artıştır; çubuk yüksekliklerindeki mesafeler doğrudan hata farkı gibi okunmamalıdır. Kesin değerleri tablodan karşılaştırıyoruz.

En küçük kareler eğitim hatasında en düşük değere sahipken doğrulamada Lasso küçük bir farkla öne çıkıyor. Ridge'de ceza 1'e yükseldiğinde iki hata da büyüyor: katsayıları fazla küçültmek bu örnekte yararlı ilişkiyi zayıflatıyor.

**Seçilen aday Lasso, $\lambda=0{,}1$.** Fakat 10,2869 ile 10,5381 arasındaki küçük doğrulama farkı, Lasso'nun genel olarak üstün olduğunu kanıtlamaz. Veri ayrımı değişince sıralama değişebilir. Bu uygulamada önceden belirlediğimiz ölçüte göre seçim yapıyoruz.

Bu noktada seçilmiş modeli sabitliyoruz. Eğitim ve doğrulamayı birleştirerek yeniden eğitmiyoruz; böylece raporlanan katsayılar ile doğrulamada seçilen model aynı kalıyor. Yeniden eğitim de ayrı bir protokol olarak önceden planlanabilir; o durumda dönüşüm ve katsayılar yeniden öğrenilir, test yine sona saklanır.

## 7. Seçilen denklemle yeni bir ölçümü hesaplayalım

Ölçeklenmiş koordinatlarda öğrenilen denklem, yuvarlatılmış değerlerle:

$$\hat y=11{,}406399z_1+2{,}710238z_2+54{,}200935.$$

Ölçekleme denklemlerini yerine koyarsak ham girdilerle de yazabiliriz:

$$w_j=\frac{v_j}{s_j},\qquad
b=c-\sum_{j=1}^{2}\frac{v_j\mu_j}{s_j}.$$

Böylece:

$$\boxed{\hat y\approx19{,}419013x_1+0{,}566962x_2+10{,}993556}.$$

Bu ikinci denklem aynı tahmini farklı koordinatlarda ifade eder. Kod, test örneklerinin tamamında ham denklem ile `Pipeline` tahminlerinin eşleştiğini kontrol eder. Katsayıların birimleri sırasıyla kPa/V ve kPa/°C farkıdır; sabit terimin birimi kPa'dır.

Yeni ölçümümüz 2 V ve 30 °C olsun. Önce sıcaklık farkını buluruz: $x_2=10$.

$$\begin{aligned}
\hat y&\approx19{,}419013\cdot2+0{,}566962\cdot10+10{,}993556\\
&\approx38{,}838026+5{,}669620+10{,}993556\\
&\approx55{,}5012\ \mathrm{kPa}.
\end{aligned}$$

Bu bir **nokta tahminidir**. Yeni ölçümün gerçek referans değerini henüz bilmiyoruz; bu yüzden o örneğin hatasını hesaplayamayız. Ayrıca öğrenilmiş katsayıların sentetik üretimdeki katsayılardan farklı olması beklenebilir: elimizde az ve gürültülü veri vardır, üstelik ceza kullanılmıştır. Katsayıyı tek başına kesin fizik yasası olarak yorumlamayız.

## 8. Şimdi test kümesini açıyoruz

Seçimden sonra yalnızca seçilmiş modeli ve önceden belirlediğimiz baseline'ı testte değerlendiriyoruz. Diğer adayları testte yarıştırmıyoruz.

$m=8$ test örneği olsun. Bu derste artık işaretini $r_i=\hat y_i-y_i$ olarak tanımlıyoruz: pozitif artık, fazla tahmin demektir.

$$\mathrm{MAE}=\frac1m\sum_{i=1}^{m}|r_i|,\qquad
\mathrm{MSE}=\frac1m\sum_{i=1}^{m}r_i^2,\qquad
\mathrm{RMSE}=\sqrt{\mathrm{MSE}}.$$

| Model | MAE (kPa) | MSE (kPa²) | RMSE (kPa) |
|---|---:|---:|---:|
| Sabit ortalama | 11,1231 | 146,7506 | 12,1141 |
| Seçilmiş Lasso | 2,8364 | 13,0605 | 3,6139 |

Örneğin ilk test satırında referans hedef yaklaşık 39,4230 kPa, tahmin 47,0358 kPa'dır:

$$r_1\approx47{,}0358-39{,}4230=7{,}6128\ \mathrm{kPa}.$$

Bu örnekte model oldukça fazla tahmin yapmıştır. Tek bir hata, tüm kümenin RMSE'sinden büyük olabilir. Sekiz karesel hatanın toplamı yaklaşık 104,4841 kPa² olduğundan:

$$\mathrm{MSE}=104{,}4841/8\approx13{,}0605,\qquad
\mathrm{RMSE}=\sqrt{13{,}0605}\approx3{,}6139\ \mathrm{kPa}.$$

Burada test MSE'sini hesaplarken örnek sayısına bölüyoruz. Ders 21'deki belirli varsayımlar altında gürültü varyansı kestirimi için kullanılan serbestlik derecesi düzeltmesi, bu test metriğiyle aynı işlem değildir.

![Sekiz test örneğinde tahminler ve artıklar](assets/22-test-tahminleri.svg)

Solda yatay eksen referans basınç, düşey eksen tahmindir. Kesikli doğru üzerindeki bir nokta hatasız tahmindir; doğrunun üstündeki noktada tahmin fazla, altındakinde azdır.

Sağda yatay eksen tahmin, düşey eksen artık değeridir. Sıfır çizgisine yakınlık küçük hata demektir. İlk örneğin yaklaşık +7,61 kPa'lık artığı burada açıkça görülür. Sonuç hoşumuza gitmedi diye bu satırı silmeyiz. Gerçek bir ölçüm hatası şüphesi varsa veri toplama süreci incelenir; değerlendirme protokolündeki değişiklik de açıkça raporlanır.

Bu sekiz noktadan gürültünün normal dağıldığını, varyansın her yerde sabit olduğunu veya modelin sahada aynı başarıyı göstereceğini çıkaramayız. Baseline'a göre iyileşme bu ayrımda belirgindir; genelleme iddiamızın kapsamı yine veri miktarı ve çalışma aralığıyla sınırlıdır.

### Aynı RMSE neyi saklayabilir?

Uygulamadaki sekiz test satırından ayrı, dört ölçümlü iki hayalî model düşün. A modeli her seferinde $+2$ kPa hata yapıyor. B modeli üç kez hatasız, bir kez $+4$ kPa fazla tahmin ediyor. **Önce tahmin et:** RMSE'ler farklı mı? İzin verilen mutlak hata en fazla $3$ kPa ise dört ölçümde hangi model sınırı aşar?

<details>
<summary>Grafiği ve hesabı aç</summary>

![Ortak ölçekte iki artık grafiği: A'da her artık artı 2 kPa, B'de ilk üçü sıfır ve dördüncüsü artı 4 kPa](assets/22-ayni-rmse-farkli-hatalar.svg)

Yatay eksende örnek numarası, dikey eksende tahmin eksi hedef var. Her panel aynı ölçeği kullanıyor. A'nın kareler toplamı $4\cdot2^2=16$, B'ninki $3\cdot0^2+4^2=16$. İkisinin de RMSE'si $\sqrt{16/4}=2$ kPa. A her ölçümde aynı yönde sapıyor; B ise bir kez $3$ kPa sınırını aşıyor. Hangisinin tercih edileceği görevin hata sınırına ve sistematik sapmanın maliyetine bağlı.

</details>

## 9. Belirsizlik hakkında ne söyleyebiliriz?

RMSE yaklaşık 3,61 kPa çıktı diye her yeni hatanın 3,61 kPa'dan küçük olacağını söyleyemeyiz. Bu değer, belirli bir test kümesindeki karesel hataların özetidir. **Kendiliğinden bir %95 tahmin aralığı oluşturmaz.**

Ders 21'deki klasik en küçük kareler aralıkları belirli model ve gürültü varsayımlarına dayanıyordu. Burada doğrulamayla seçilmiş, ceza içeren bir Lasso modeli var. O formülleri hiçbir değişiklik yapmadan bu modele uygulamak doğru olmaz. Dolayısıyla bu uygulama bir nokta tahmini ve test hata özeti raporlar; hesaplamadığı bir güven veya tahmin aralığını varmış gibi sunmaz.

Ayrıca 1–3 V aralığında öğrenmek, örneğin 8 V'ta güvenilir tahmin garantisi vermez. Çalışma aralığının dışına çıkmak **ekstrapolasyondur**. Denklem sayı üretse bile veri o bölgedeki davranışı desteklememiş olabilir.

## 10. Uygulamayı çalıştırma

Python 3.11 veya üzeriyle, tercihen ayrı bir sanal ortamda, depo kökünden:

```bash
python -m pip install -r 02-ogrenmenin-matematigi/code/22-requirements.txt
python 02-ogrenmenin-matematigi/code/22-sensor-uygulamasi.py
```

Deneyde kullanılan paket sürümleri gereksinim dosyasında sabitlenmiştir. Kod dosya yollarını kendi konumuna göre bulur. Ekrana adayların eğitim/doğrulama MSE'lerini, seçilen modeli, test metriklerini ve yeni girişin tahminini yazar. Grafikler ve sonuç dosyası yeniden üretilir.

| Dosya | İçerik |
|---|---|
| [22-sensor.csv](data/22-sensor.csv) | Sabit veri ve her satırın eğitim/doğrulama/test rolü |
| [22-sensor-uygulamasi.py](code/22-sensor-uygulamasi.py) | Ölçekleme, aday eğitimi, seçim, değerlendirme ve grafik üretimi |
| [22-requirements.txt](code/22-requirements.txt) | Deneyde kullanılan doğrudan paket sürümleri |
| [22-sonuclar.json](results/22-sonuclar.json) | Yuvarlatılmamış metrikler, katsayılar ve sekiz test tahmini |

Kodun karar sırasını incelerken şuna bak: önce eğitim ve doğrulama sonuçlarıyla `selected` belirleniyor; ardından o sabit model test girdilerine uygulanıyor. Test hedefleri seçim ölçütüne girmiyor.

## 11. Anlama kontrolü

1. Standardizasyonu 32 satırın tamamından hesaplasaydık hangi sınırı ihlal etmiş olurduk?
2. En küçük karelerin eğitim MSE'si daha düşükken neden Lasso seçildi?
3. Yeni ölçüm 2 V ve 30 °C ise modele ikinci girdi olarak hangi sayı verilir? Yaklaşık tahmin nedir?
4. Test RMSE'si 3,61 kPa iken bir test hatası nasıl 7,61 kPa olabilir?
5. Testi gördükten sonra yeni beş $\lambda$ değeri deneyip bu testte en iyisini seçersek ne değişir?

<details>
<summary>Çözümleri aç</summary>

1. Dönüşümün öğrenilmesine doğrulama ve test girdilerini katmış olurduk. Bu protokolde dönüşüm yalnızca eğitimden öğrenilmelidir.
2. Önceden belirlediğimiz seçim ölçütü eğitim hatası değil, doğrulama MSE'sidir. Lasso'nun doğrulama MSE'si bu aday listesinde en küçüktür; küçük fark genel üstünlük kanıtı değildir.
3. Sıcaklık farkı $30-20=10$ verilir. Tahmin yaklaşık 55,5012 kPa'dır. Ham sıcaklık olan 30'u doğrudan vermek farklı bir özellik tanımı kullanmak olur.
4. RMSE bir üst sınır değil, tüm karesel hataların ortalamasının kareköküdür. Büyük bir hata diğer küçük hatalarla birlikte bu özeti oluşturabilir.
5. Testi model seçimi için kullanmış oluruz. Sonuç artık bağımsız bir son değerlendirme değildir; yeni protokol için dokunulmamış veri gerekir.

</details>

### Karışık tekrar: Hangi hesap, hangi karar?

Denklemleri kapatıp önce kendin cevapla. Özellikle bir sayıyı değiştirirken **neyi sabit tuttuğunu** söyle.

1. Yeni bir gerilim geldi ve basınç tahmini istiyoruz. Tek girdili doğrusal hesabı yaz. Yalnızca bias $+1$ kPa değişirse sonuç ne olur?
2. Bir modelde iki hatanın büyüklüğü $1$ ve $4$ kPa. Büyük hataya daha fazla ağırlık vermek için hangi hata hesabını seçersin? Parametreyi bir sonraki adımda hangi hesap değiştirir?
3. Üç farklı Ridge cezasından birini seçeceğiz. Ölçekleri hangi veriden öğrenir, ceza gücünü hangi veride seçer, son RMSE'yi hangi veride raporlarız?
4. Aynı şartlarda yeni bir ölçümün gürültüsü daha fazla. Burada hangi sembolü değiştirirsin: $\lambda$, $\eta$ veya $\sigma$? Model katsayılarına daha güçlü ceza vermek için hangisini değiştirirsin?

<details>
<summary>Cevapları aç</summary>

1. $\hat y=wx+b$. $w$ ve giriş sabitken tahmin her girişte $1$ kPa artar. Bu doğrudan tahmindir; nöronda aynı hesap aktivasyon öncesinde yer alabilir.
2. Kare kaybı (tüm örnekler için MSE) büyük hatayı daha güçlü büyütür: oran $16/1$ olur; mutlak kayıpta $4/1$ olur. Gradyan inişi kullanıyorsak güncelleme kuralı parametreyi değiştirir. MSE tek başına adım atmaz.
3. Ölçekleri eğitimden öğreniriz, adayları doğrulamada karşılaştırırız, seçilmiş modeli testte değerlendiririz.
4. Saçılma $\sigma$ ile, katsayı cezası $\lambda$ ile değişir. $\eta$ sadece gradyan inişi gibi bir yöntemde güncellemenin adım büyüklüğüdür.

</details>

Sorulardan birinde takılırsan [Denklemleri hatırlama rehberinde](DENKLEMLERI-HATIRLA.md) o hesabın hangi derste ilk kurulduğunu ve nerede tekrar kullanıldığını bul.

## Bölümün kapanışı ve sonraki adım

02 bölümünün 13–22 arasındaki **10 dersi artık okumaya hazır**. İçeriğin hazırlanması ile konunun öğrenilmesi ayrı şeylerdir; yol haritasındaki kişisel öğrenme kutularını kendi anlama kontrollerine göre işaretleyebilirsin.

Bu bölümün sonunda bir regresyon problemini girdisi ve hedefiyle tanımlayabilir, kaybını yazabilir, parametrelerin nasıl bulunduğunu açıklayabilir ve eğitim başarısını bağımsız değerlendirmeden ayırabilmelisin. Bu uygulamayı kendi cümlelerinle anlatabiliyorsan sonraki bölüm için iyi bir temel kurmuşsun demektir.

[03 — Klasik makine öğrenmesi](../03-klasik-makine-ogrenmesi/README.md) başladı. [Ders 23 — Lojistik regresyona giriş: skordan olasılığa](../03-klasik-makine-ogrenmesi/23-lojistik-regresyona-giris.md), tanıdık $wx+b$ hesabını basınç tahmini yerine sınıf olasılığı üreten bir modelin ara skoru olarak kullanıyor.

## Kaynaklar

- [scikit-learn — Common pitfalls: data leakage](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage): dönüşümlerin eğitimden öğrenilmesi ve değerlendirme ayrımı.
- [scikit-learn — Pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.Pipeline.html): dönüşüm ile tahmin ediciyi aynı nesnede birleştirmek.
- [scikit-learn — Linear models](https://scikit-learn.org/stable/modules/linear_model.html): Ridge ve Lasso amaç fonksiyonları. Veri, hesaplar ve grafikler bu ders için hazırlanmıştır.

[Önceki ders: Olasılıksal yorum ve belirsizlik](21-olasiliksal-yorum-ve-belirsizlik.md) · [Bölüm girişine dön](README.md) · [Sonraki ders: Skordan olasılığa](../03-klasik-makine-ogrenmesi/23-lojistik-regresyona-giris.md)
