# Ders 21 — Regresyonun olasılıksal yorumu ve belirsizlik

[Bölüm girişine dön](README.md) · [Önceki ders: Ölçekleme ve düzenlileştirme](20-olcekleme-ve-duzenlilestirme.md)

**Ana soru:** Bir tahminin çevresindeki belirsizliği nasıl ifade ederiz ve bunun kare hata ile ilişkisi nedir?

Şimdiye kadar modelimiz bir sayı üretiyordu. Örneğin “bu gerilimde basınç tahmini 50 kPa” diyorduk. Fakat aynı koşulda ölçümü tekrarlasak değerler değişebilir. Ayrıca sonlu veriden bulduğumuz doğru da kesin olarak bilinmez.

Bu derste bu iki belirsizliği ayıracak, normal dağılım altında en küçük karelerin olasılıksal anlamını kuracak ve güven aralığı ile öngörü aralığını hesaplayacağız.

**Ders sonunda:** Olasılık yoğunluğu ile olasılığı ayırabilecek; normal gürültü varsayımından kare hata amacına geçebilecek; MSE ile gürültü varyansı tahmininin farkını açıklayabilecek; ortalama ilişki ve yeni ölçüm için farklı aralıklar kurabileceksin.

**Ön koşul:** [14. ders](14-dogrusal-regresyon.md), [15. ders](15-kayip-fonksiyonu.md) ve [19. ders](19-matrislerle-en-kucuk-kareler.md). Yeni olasılık sembollerini burada tanımlıyoruz. Aralık formüllerinin kapsamını açıkça belirtiyoruz.

## 1. Aynı girdide neden farklı hedefler görüyoruz?

Gerilim $x=2$ V'de ölçümü tekrarladığımızı düşünelim. Referans basınç kayıtları $49{,}2$, $50{,}8$, $48{,}9$, $51{,}1$ kPa olabilir. Giriş aynı görünse de sensör gürültüsü ve izlenmeyen küçük değişimler hedefi etkileyebilir.

Bir ölçüm modelini şöyle yazalım:

$$
Y=f(x;\boldsymbol\theta)+\varepsilon
$$

| Sembol | Anlamı |
|---|---|
| $x$ | Verilmiş giriş |
| $f(x;\boldsymbol\theta)$ | Girişe karşılık modellediğimiz ortalama ilişki |
| $\boldsymbol\theta$ | Model parametreleri; doğrusal modelde ağırlıklar ve bias |
| $\varepsilon$ | Ortalama ilişki çevresindeki rastgele sapma |
| $Y$ | Henüz gözlenmemiş hedefi temsil eden rastgele değişken |
| $y$ | Bir ölçümde gözlenen sayısal hedef |

Büyük $Y$, bir sonraki ölçümün hangi değer olacağını önceden bilmediğimizi vurgular. Ölçüm yapıldığında örneğin $y=49{,}2$ elde ederiz.

Gürültünün, giriş bilindiğinde ortalamasını sıfır kabul edersek:

$$
\mathbb E[Y\mid x]=f(x;\boldsymbol\theta)
$$

$\mathbb E$, **beklenen değer (expected value)**; dik çizgi burada “$x$ verilmişken” anlamındadır, mutlak değer değildir. Beklenen değer, aynı koşulda çok sayıda tekrarın ortalama davranışıdır; tek ölçümün aynen bu değeri vermesi gerekmez.

Sistematik sıcaklık etkisi gibi açıklanmamış bir yapı varsa, onu yalnızca rastgele gürültü saymak uygun olmayabilir. Önce ortalama modelinin yeterliliğini de sorgularız.

## 2. Normal dağılım varsayımı

Basit bir başlangıç olarak:

$$
\varepsilon\sim\mathcal N(0,\sigma^2)
$$

varsayalım. $\sim$, “bu dağılıma sahiptir”; $\mathcal N$, **normal dağılım (normal distribution)** demektir. Gaussian dağılımı da denir.

İlk sayı ortalama $0$, ikinci sayı **varyans (variance)** $\sigma^2$'dir. $\sigma>0$, **standart sapmadır (standard deviation)**. Gürültü kPa birimindeyse standart sapma kPa, varyans kPa² birimindedir.

Böylece hedefin girişe bağlı dağılımı:

$$
Y\mid x\sim\mathcal N(f(x;\boldsymbol\theta),\sigma^2)
$$

olur. Dağılımın merkezi modelin tahmini, yayılımı sigma ile belirlenir.

Bu bir **varsayımdır**. Kare hata hesabı yapabiliyor olmamız, ölçümlerin gerçekten normal dağıldığını kanıtlamaz.

## 3. Yoğunluk, tek başına olasılık değildir

Normal dağılımın yoğunluğu:

$$
p(y\mid x,\boldsymbol\theta,\sigma)
=\frac1{\sqrt{2\pi}\sigma}
\exp\left[-\frac{(y-f(x;\boldsymbol\theta))^2}{2\sigma^2}\right]
$$

$p$, **olasılık yoğunluğudur (probability density)**. $\pi\approx3{,}14159$; $\exp(u)=e^u$ üstel fonksiyondur. Parantezde hedefin model ortalamasından uzaklığı bulunur; uzaklık büyüdükçe yoğunluk azalır.

Olasılık, tek bir yükseklik değil, bir aralıkta eğrinin altında kalan **alandır**. Sürekli dağılımda tam bir sayıya, örneğin $Y=50$'ye eşit olma olasılığı sıfırdır; $49$ ile $51$ gibi bir aralığın olasılığı pozitif olabilir.

Örneğin ortalama $50$ kPa ve $\sigma=2$ kPa ise:

$$
P(48\leq Y\leq52)\approx0{,}6827
$$

Büyük $P$, olasılığı gösterir. Burada ortalamanın bir standart sapma altı ile üstü arasını hesapladık.

Bu normal modelde yaklaşık %95'lik merkez aralık:

$$
50\pm1{,}96\cdot2
=[46{,}08,\ 53{,}92]\ \text{kPa}
$$

$\pm$, hem çıkarıp hem eklemek demektir. **Bu hesapta ortalama ve sigma biliniyor kabul ediliyor.** Sonlu veriden ikisini de tahmin ettiğimiz durumu daha sonra ayrıca hesaplayacağız.

![Normal dağılımda yayılım ve alanla olasılık hesabı](assets/21-normal-ve-alan.svg)

Solda merkez aynı, standart sapmalar farklıdır. Yayılım büyüdüğünde eğri genişler, tepesi alçalır; toplam alan yine birdir. Sağda $\sigma=2$ kPa için $48$–$52$ arası boyalı alan yaklaşık %68,27'dir.

Dikey eksen birimi $1/\text{kPa}$'dır. Yoğunluğun yüksekliği yüzde değildir. Başka birimde yazmak yükseklikleri değiştirir; aynı fiziksel aralığın olasılığı değişmez.

## 4. En küçük kareler neden normal gürültüyle bağlantılı?

Şimdi girdileri verilmiş, gözlemleri birbirinden bağımsız ve gürültü varyansı bütün girdilerde aynı kabul edelim. Bu son özelliğe **sabit varyans (homoscedasticity)** denir.

Bir parametre adayını değerlendirmek için bütün gözlenen hedeflerin yoğunluklarını çarparız:

$$
\mathcal L(\boldsymbol\theta)
=\prod_{i=1}^{n}
p(y^{(i)}\mid x^{(i)},\boldsymbol\theta,\sigma)
$$

$\prod$, “terimleri çarp” işaretidir. $\mathcal L$, **olabilirlik (likelihood)** adıdır. Veri sabitken parametre adaylarını değerlendirir. Önceki derslerdeki kayıp $L$ ile karıştırmamak için farklı yazı biçimi kullandık.

**En çok olabilirlik (maximum likelihood)**, gözlenen veri için bu çarpımı en büyük yapan parametreleri seçer. Olabilirlik, parametrelerin olasılık dağılımı değildir; onları karşılaştıran bir fonksiyondur.

Çok sayıda küçük sayıyı çarpmak yerine logaritma alabiliriz. **Doğal logaritma** $\log$, burada $e$ tabanındadır. Çarpımı toplama dönüştürür ve sıralamayı korur. Negatif logaritmayı en küçük yapmak, olabilirliği en büyük yapmakla eşdeğerdir.

Normal yoğunlukları yerine koyarsak:

$$
-\log\mathcal L
=\frac n2\log(2\pi\sigma^2)
+\frac1{2\sigma^2}
\sum_i\left(y^{(i)}-f(x^{(i)};\boldsymbol\theta)\right)^2
$$

Sabit pozitif sigma için ilk terim parametrelere bağlı değildir. İkinci terimdeki katsayı da pozitif sabittir. Bu yüzden parametre seçimi:

$$
\sum_i\left(y^{(i)}-f(x^{(i)};\boldsymbol\theta)\right)^2
$$

ifadesini en küçük yapmaya indirgenir. **Bağımsız, sıfır ortalamalı, sabit varyanslı normal hata modeli altında en küçük kareler bir en çok olabilirlik çözümüdür.**

Önemli sınır: En küçük kareleri uygulamak için normal dağılım varsaymak zorunda değildik. Bu varsayım, yaptığımız işlemi olasılıksal olarak yorumlamanın belirli bir yoludur.

### Varsayım değişince ne değişir?

**Hesaplamadan önce:** Gürültünün standart sapması $\sigma$, bütün ölçümler için ortak ve sabit. Bu değeri $\sigma$'dan $2\sigma$'ya çıkarırsak aynı veride hangi doğru kareler toplamını en küçük yapar? Peki gürültü artık her girdide farklıysa aynı sonuca güvenebilir miyiz?

<details>
<summary>Olabilirlik denkleminden kontrol et</summary>

Ortak $\sigma$ ikiye katlanınca kareler toplamının önündeki $1/(2\sigma^2)$ çarpanı dörtte bire iner. Logaritmalı ilk terim değişir fakat doğruya bağlı değildir. Dolayısıyla aday doğruların sıralaması değişmez; aynı doğru seçilir. Buna karşılık gürültü modeli ölçümlerin daha geniş saçılmasını bekler.

Bağımsız normal ölçümler için standart sapmalar farklı ve önceden biliniyorsa, artık her karenin önünde farklı bir $1/(2\sigma_i^2)$ bulunur. Burada $\sigma_i$ ilgili ölçümün standart sapmasıdır. Daha çok saçılan ölçümün karesi daha az ağırlık alır; en iyi doğru değişebilir. Bu örnekte $\sigma$ gürültüyü, [Ders 20'deki](20-olcekleme-ve-duzenlilestirme.md) $\lambda$ katsayı cezasını, [Ders 16'daki](16-gradyan-inisi.md) $\eta$ ise güncelleme adımını anlatır.

</details>

### MSE bir noktada neden ortalamayı seçer?

Aynı $x$ girdisinde olası hedefleri düşün. Yeterli ikinci moment varsa, bu hedeflerin koşullu ortalamasını $m=E[Y\mid X=x]$ diye yazalım. Bir tek sayı $a$ tahmin edeceğiz. $Y-a=(Y-m)+(m-a)$ yazıp kareyi açınca:

$$
E[(Y-a)^2\mid X=x]
=E[(Y-m)^2\mid X=x]+(m-a)^2.
$$

Çapraz terim sıfırdır, çünkü $E[Y-m\mid X=x]=0$. Birinci terim tahminimiz $a$'ya bağlı değildir; ikinci terim $a=m$ olunca sıfır olur. Bu yüzden **karesel hata altında ideal nokta tahmini koşullu ortalamadır**. Bu sonuç normal dağılım gerektirmez; ayrıca sonlu veriden eğittiğimiz doğrusal modelin bu ortalamayı kusursuz öğreneceğini söylemez.

Hedef sadece $0$ ya da $1$ olursa aynı ortalama, $0\cdot P(Y=0\mid X=x)+1\cdot P(Y=1\mid X=x)$ demektir: yani **sınıf 1'in koşullu olasılığı**. Bu fikir [ikili sınıflandırmaya](../01-temeller/08-regresyon-ve-siniflandirma.md) köprü kurar.

## 5. Ortalama tahmini ile yeni ölçüm belirsizliği

İki ayrı soru var:

| Soru | Kaynağı | Daha çok uygun veri neyi azaltabilir? |
|---|---|---|
| Ortalama ilişkiyi ne kadar iyi biliyoruz? | Sonlu veriden parametre tahmini | Parametre belirsizliğini |
| Bir sonraki tek ölçüm ortalamadan ne kadar sapabilir? | Ölçümün rastgele değişimi | Sadece daha çok eğitim verisi bu sapmayı yok etmez |

Gürültünün, sabit bir model ve özellik kümesi altında kalan rastgele kısmına **aleatorik belirsizlik (aleatoric uncertainty)** denir. Model veya parametreleri yeterince bilmemekten kaynaklanan kısma **epistemik belirsizlik (epistemic uncertainty)** denir.

Bu ayrım kullandığımız bilgiye bağlıdır. Daha iyi bir sensör veya eksik sıcaklık özelliğini eklemek, daha önce gürültü gibi görünen değişimin bir kısmını azaltabilir. “Rastgele” demek her koşulda azaltılamaz demek değildir.

## 6. Yeni bir küçük veriyle sigma'yı tahmin edelim

Aralık hesabı için tek girdili, cezasız doğrusal regresyona dönelim. Bu defa altı sentetik eğitim örneği kullanalım:

| $x$ (V) | $y$ (kPa) | $\hat y=20x+10$ | Artık $\hat y-y$ |
|---:|---:|---:|---:|
| $1$ | $31$ | $30$ | $-1$ |
| $2$ | $48$ | $50$ | $2$ |
| $3$ | $71$ | $70$ | $-1$ |
| $4$ | $91$ | $90$ | $-1$ |
| $5$ | $108$ | $110$ | $2$ |
| $6$ | $131$ | $130$ | $-1$ |

Bu tablo öğretim için bilinçli seçildi. Altı sayıdan normal dağılım varsayımını doğruladığımızı iddia etmiyoruz.

En küçük kareler katsayıları $w=20,b=10$ çıkar. Artıkların toplamı ve girişlerle çarpımlı toplamı sıfırdır; 19. dersteki optimum koşulu sağlanır.

Kareler toplamı:

$$
S=1+4+1+1+4+1=12\ \text{kPa}^2
$$

MSE:

$$
\text{MSE}=\frac Sn=\frac{12}{6}=2\ \text{kPa}^2
$$

Normal modelde varyansın en çok olabilirlik tahmini de $S/n=2$ olur. Fakat standart cezasız regresyonda gürültü varyansını tahmin etmek için sıklıkla:

$$
s^2=\frac{S}{n-p}
$$

kullanılır. $p$, bias dahil veriden tahmin edilen bağımsız parametre sayısıdır. Burada $p=2$:

$$
s^2=\frac{12}{6-2}=3\ \text{kPa}^2,
\qquad s=\sqrt3\approx1{,}732\ \text{kPa}
$$

$n-p=4$, **artık serbestlik derecesidir (residual degrees of freedom)**. Aynı veriden iki parametre öğrenildiği için eğitim artıkları ham gürültüyü olduğundan küçük gösterebilir; bu düzeltme doğru doğrusal model ve eşit varyans koşullarında varyans tahminini düzeltir.

**MSE, $s^2$ ve sigma'nın gerçek değeri aynı kavram değildir.** $s^2$ bir tahmindir; gerçek $\sigma^2$ bilinmez. Ridge/Lasso gibi cezalı modellere bu $n-p$ formülünü doğrudan taşımıyoruz.

## 7. Güven aralığı ve öngörü aralığı

Aşağıdaki formüllerde şu koşulları kabul ediyoruz: doğru ortalama biçimi doğrusal; girdiler verilmiş; hatalar bağımsız, sıfır ortalamalı, normal ve aynı pozitif varyansa sahip; yeni ölçüm eğitim hatalarından bağımsız; model cezasız en küçük karelerle uydurulmuş.

Yeni giriş $x_0$ için tahmin:

$$
\hat\mu_0=\hat wx_0+\hat b
$$

$\mu$ burada gerçek ortalamayı, şapkalı $\hat\mu$ onun tahminini gösterir.

Bir yardımcı sayı tanımlayalım:

$$
h_0=\frac1n+
\frac{(x_0-\bar x)^2}{\sum_i(x^{(i)}-\bar x)^2}
$$

$\bar x$, eğitim girdilerinin ortalamasıdır. $h_0$, giriş konumunun ve veri düzeninin belirsizliğe etkisini özetleyen birimsiz sayıdır.

Ortalama tahmininin **standart hatası (standard error)**:

$$
\operatorname{SE}_{\text{ortalama}}=s\sqrt{h_0}
$$

Yeni tek ölçümün tahmin hatası için:

$$
\operatorname{SE}_{\text{yeni}}=s\sqrt{1+h_0}
$$

Fazladan $1$, yeni ölçümün kendi rastgele sapmasını ekler. Bağımsız katkılarda varyanslar toplanır; standart sapmaları doğrudan toplamayız.

İki taraflı %95 aralıklar:

$$
\text{Ortalama için güven aralığı: }
\hat\mu_0\pm t_{0{,}975,n-p}s\sqrt{h_0}
$$

$$
\text{Yeni ölçüm için öngörü aralığı: }
\hat\mu_0\pm t_{0{,}975,n-p}s\sqrt{1+h_0}
$$

**Güven aralığı (confidence interval)** bilinmeyen ortalamayı, **öngörü aralığı (prediction interval)** yeni tek hedefi ele alır.

$t_{0{,}975,n-p}$, **Student t dağılımından** alınan çarpandır. $0{,}975$ altında %97,5 alan bulunan sınırdır; iki tarafta %2,5 bırakır. Sigma veriden tahmin edildiği için, küçük örnekte sabit $1{,}96$ yerine bu daha büyük çarpanı kullanırız. Bu t sembolü önceki dersteki güncelleme numarası değildir.

## 8. Sayısal aralık hesabı

$x_0=3{,}5$ V seçelim. Bu, eğitim girişlerinin ortalamasıdır:

$$
\bar x=3{,}5,\qquad
\sum_i(x^{(i)}-\bar x)^2=17{,}5
$$

Dolayısıyla:

$$
h_0=\frac16+\frac0{17{,}5}=\frac16
$$

Nokta tahmini:

$$
\hat\mu_0=20\cdot3{,}5+10=80\ \text{kPa}
$$

Standart hatalar:

$$
s\sqrt{h_0}=\sqrt{3/6}=\sqrt{0{,}5}\approx0{,}7071
$$

$$
s\sqrt{1+h_0}=\sqrt{3(1+1/6)}
=\sqrt{3{,}5}\approx1{,}8708
$$

Dört serbestlik derecesinde $t_{0{,}975,4}\approx2{,}7764$:

| Aralık | Hesap (kPa) | Sonuç (kPa) |
|---|---|---|
| Ortalama güven aralığı | $80\pm2{,}7764\cdot0{,}7071$ | Yaklaşık $[78{,}037,\ 81{,}963]$ |
| Yeni ölçüm öngörü aralığı | $80\pm2{,}7764\cdot1{,}8708$ | Yaklaşık $[74{,}806,\ 85{,}194]$ |

İki nokta tahmini de $80$ kPa'dır; belirsizlikleri farklıdır.

![Ortalama için güven aralığı ve yeni ölçüm için öngörü aralığı](assets/21-guven-ve-ongoru.svg)

Mavi çizgi ortalama tahmini, koyu alan ortalama güven aralığı, açık alan daha geniş öngörü aralığıdır. Kesikli çizgi $x_0=3{,}5$ konumunu gösterir.

Ortalamadan uzaklaştıkça $h_0$ büyür ve aralıklar genişler. Bunlar **her seçilen giriş için noktasal aralıklardır**; çizginin tamamını aynı anda %95 kapsayan ortak bir bant hesabı değildir.

## 9. %95'i nasıl yorumlamalıyız?

Güven aralığının klasik, frekansçı anlamı şudur: aynı deney düzeninden yeniden yeniden veri toplayıp aynı yöntemi uygularsak, kurduğumuz aralıklar gerçek ortalamayı yaklaşık %95 oranında kapsar; varsayımlar altında formülün hedeflediği kapsama budur.

Hesaplanan tek aralığın içine gerçek ortalamanın “%95 olasılıkla yerleştiğini” söylemek aynı yorum değildir. Gerçek ortalama sabit, veriden üretilen aralık rastgeledir. Parametreye olasılık atayan Bayesçi yorum için ayrı bir model gerekir.

Öngörü aralığındaysa gelecekteki ölçüm de rastgeledir. Aynı süreçte yeni eğitim verisi ve yeni hedeflerle değerlendirdiğimizde yöntem %95 kapsama hedefler.

%95 bir garanti değildir. Gelecek ölçümlerin tamamının aralıkta kalması beklenmez. Daha yüksek kapsama seçmek genellikle daha geniş aralıklar verir.

## 10. Kodu hesapla eşleştirelim

```python
import numpy as np
from scipy.stats import t

x = np.arange(1.0, 7.0)
y = np.array([31., 48., 71., 91., 108., 131.])
A = np.column_stack([x, np.ones(len(x))])

theta, _, rank, _ = np.linalg.lstsq(A, y, rcond=None)
residual = A @ theta - y

n, p = A.shape
S = residual @ residual
s2 = S / (n - p)

x0 = 3.5
prediction = np.array([x0, 1.0]) @ theta
h0 = 1 / n + (x0 - x.mean())**2 / np.sum((x - x.mean())**2)
critical = t.ppf(0.975, df=n - p)

mean_halfwidth = critical * np.sqrt(s2 * h0)
new_halfwidth = critical * np.sqrt(s2 * (1 + h0))

print(theta)  # [20. 10.]
print(prediction - mean_halfwidth, prediction + mean_halfwidth)
print(prediction - new_halfwidth, prediction + new_halfwidth)
assert rank == p and n > p
```

$\texttt{ppf}$, verilen alanın altında kaldığı dağılım sınırını hesaplar. $\texttt{df}$ serbestlik derecesidir. Kod, tek girdili ve bias içeren bu standart model içindir; başka modelin aralıklarına otomatik olarak genellenmez.

## 11. Bu belirsizlik hesabı neleri kaçırabilir?

| Varsayım bozulursa | Olası sonuç | İncelenecek konu |
|---|---|---|
| Hata yayılımı girişle değişiyorsa | Bazı aralıklar gereğinden dar kalabilir | Değişen varyans: heteroscedasticity |
| Ardışık hatalar bağımlıysa | Etkin bilgi miktarı abartılabilir | Zaman bağımlılığı |
| Gerçek ortalama eğri, model doğruysa | Sistematik sapma gürültü sayılabilir | Model biçimi ve artık yapısı |
| Uygulama koşulları değişirse | Eski aralıkların kapsaması bozulabilir | Dağılım değişimi |
| Giriş ölçümü önemli hata taşıyorsa | Standart sabit-girdi hesabı yetersiz kalabilir | Giriş belirsizliği |

Aralıkların dar olması modelin doğru olduğunu kanıtlamaz. Ölçmediğimiz sıcaklık veya yeni çalışma aralığı gibi sorunlar bu standart formülde kendiliğinden yer almaz.

Bu küçük örnekte aralıkları hesapladık; gerçek bir sistemde %95 kapsama sağlandığını deneysel olarak göstermedik. Ayrı veride hem tahmin hatasını hem aralık kapsamasını ve genişliğini değerlendirmeliyiz. Model veya ayar seçimi sırasında test verisini kullanmama kuralı burada da geçerlidir.

## 12. Anlama kontrolü

1. Normal yoğunluğun bir noktadaki yüksekliği neden yüzde değildir?
2. Aynı giriş için ortalama güven aralığı ile öngörü aralığından hangisi daha geniştir? Neden?
3. Altı örnekli hesabımızda MSE neden $2$, gürültü varyansı tahmini $s^2$ neden $3$ çıktı?
4. Daha çok eğitim verisi yeni tek ölçümün bütün rastgele sapmasını yok eder mi?

<details>
<summary>Yanıtları aç</summary>

1. Yoğunluğun birimi hedef biriminin tersidir; olasılığı elde etmek için bir aralıktaki alanı hesaplarız. Sürekli dağılımda tam bir noktanın olasılığı sıfırdır.
2. Aynı koşullarda öngörü aralığı daha geniştir. Ortalama tahmininin belirsizliğine yeni ölçümün kendi varyansı da eklenir.
3. Kareler toplamı $12$; MSE için $n=6$'ya, standart varyans tahmininde iki parametre öğrenildiği için $n-p=4$'e böldük.
4. Hayır. Ortalama ilişkiyi daha iyi öğrenebiliriz; sabit bilgi ve ölçüm modelinde yeni ölçümün kendi rastgele değişimi devam eder.

</details>

## Kaynak ve sonraki adım

Ana okuma: [Dive into Deep Learning — Linear Regression](https://d2l.ai/chapter_linear-regression/linear-regression.html), **The Normal Distribution** ve **Maximum Likelihood** başlıkları. En küçük kareler ile normal hata modeli arasındaki bağlantıya odaklan.

Aralıklar: NIST'in [ortalama yanıtın tahmini](https://www.itl.nist.gov/div898/handbook/pmd/section5/pmd511.htm) ve [yeni tek yanıtın öngörülmesi](https://www.itl.nist.gov/div898/handbook/pmd/section5/pmd512.htm) açıklamaları. Varyans tahmini için [Least Squares](https://www.itl.nist.gov/div898/handbook/pmd/section4/pmd431.htm). Veriler, grafikler ve sayısal hesaplar bu ders için ayrıca hazırlanmıştır.

[22. ders okumaya hazır](22-bolum-tekrari-ve-uctan-uca-uygulama.md). Veri ayrımı, ölçekleme, model seçimi ve son değerlendirmeyi aynı sensör uygulamasında birleştiriyoruz. **02 bölümünün içerikleri bu son dersle tamamlandı.**

[Önceki ders: Ölçekleme ve düzenlileştirme](20-olcekleme-ve-duzenlilestirme.md) · [Bölüm girişine dön](README.md)

**Sonraki ders:** [Ders 22 — Bölüm tekrarı ve uçtan uca uygulama](22-bolum-tekrari-ve-uctan-uca-uygulama.md).
