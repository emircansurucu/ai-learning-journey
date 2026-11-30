# Ders 23 — Lojistik regresyona giriş: skordan olasılığa

[03 — Klasik makine öğrenmesi](README.md) · [Önceki ders: Bölüm tekrarı ve uygulama](../02-ogrenmenin-matematigi/22-bolum-tekrari-ve-uctan-uca-uygulama.md)

**Ana soru:** İki seçenekli bir problemde, tanıdığımız $wx+b$ hesabını nasıl olasılık tahminine çeviririz? Modelin verdiği olasılık hangi noktada sınıf kararına dönüşür?

**Ön koşul:** [Ağırlık ve bias](../01-temeller/10-agirlik-ve-bias.md), [aktivasyon](../01-temeller/11-aktivasyon-fonksiyonu.md) ve temel üstel fonksiyon. Logaritmayı kullanacağımız yerde hatırlayacağız. Bu derste $w$ ve $b$ verilidir; onları veriden öğrenme konusuna bir sonraki derste başlayacağız.

## 1. Ölçümden cevap üretelim

Bir LiDAR sisteminin birbirine yakın noktaları gruplayıp bir küme oluşturduğunu düşün. Her küme için sorumuz: **Bu küme gerçek bir nesneye mi ait?** Basit bir öğretim örneği olarak yalnızca kümedeki nokta sayısı $N$'yi kullanalım. Referans nokta sayısını 10, ölçeği 5 seçip

$$x=\frac{N-10}{5}$$

yazalım. $N=5,10,15$ için $x$ sırasıyla $-1,0,1$ olur. $x=0$ burada **10 nokta** demektir. Bu sayılar örnek için seçildi; gerçek veriden çıkarılmadı. Nokta sayısı tek başına bir nesnenin varlığını belirlemeye yetmez.

Gerçek etiket $y=1$ ise küme bir nesneye aittir; $y=0$ ise değildir. Ancak aynı sayıda noktası olan iki kümenin etiketi farklı olabilir. Bu yüzden önce **bu girdide sınıf 1 için bir olasılık tahmini** üretelim. Sonra ihtiyacımıza göre bu tahmini bir karara çevirebiliriz.

## 2. Neden doğrudan doğru denklemini kullanmıyoruz?

[Ders 14'te](../02-ogrenmenin-matematigi/14-dogrusal-regresyon.md) $wx+b$ hesabının sonucu doğrudan basınç tahminiydi. Şimdi [Ders 10'daki](../01-temeller/10-agirlik-ve-bias.md) birimsiz örneğe dönelim:

$$z=wx+b=2x+1.$$

$w$ ağırlık, $b$ sabit terim, $z$ ise **ara skor**. Burada $z$ birimsizdir. $x=-1$ için $z=-1$, $x=1$ için $z=3$: ikisi de geçerli birer skor, fakat olasılık olarak kullanamayız. Olasılığın 0 ile 1 arasında kalması gerekir.

Bir yol, $z$'nin işaretine bakıp doğrudan karar vermektir: $z<0$ ise 0, aksi hâlde 1. Ama o zaman $z=0{,}01$ ile $z=5$ arasındaki farkı kaybederiz; ikisi de aynı sınıfı verir. **Skorun sıralamasını koruyan, 0 ile 1 arasında yumuşak geçiş yapan bir dönüşüm** istiyoruz.

## 3. Sigmoid: skordan olasılık tahminine

[Ders 11'de](../01-temeller/11-aktivasyon-fonksiyonu.md) tanıdığımız sigmoid'i uygulayalım:

$$p(x)=\sigma(z)=\frac{1}{1+e^{-z}},\qquad z=wx+b.$$

$\sigma$ burada sigmoid fonksiyonunun adı, $e$ doğal üstel fonksiyonun tabanıdır. $p(x)$, modelin **$X=x$ girdisi verildiğinde $Y=1$ olma olasılığına ilişkin tahmini**. Birimsizdir. Modelin sınıf 0 için verdiği olasılık $1-p(x)$ olur; iki olasılık toplamda 1 eder.

Formüle bakarak üç davranışı çıkarabiliriz:

- $z=0$ ise $e^0=1$, dolayısıyla $p=1/2$.
- $z$ büyürken $e^{-z}$ küçülür, payda küçülür ve $p$ 1'e yaklaşır.
- $z$ küçülürken $e^{-z}$ büyür, payda büyür ve $p$ 0'a yaklaşır.

Sonlu bir skor için $e^{-z}$ her zaman pozitiftir; bu yüzden $p$ tam 0 veya 1 olmaz. Skorlar büyüklük sıralarını korur, fakat olasılıktaki değişim her yerde aynı değildir. Uçlarda eğri yatar: Skoru biraz daha büyütmek, zaten 1'e çok yakın olan bir tahminde az fark yaratır.

### Elle hesaplayalım

$N=5$ için $x=-1$, dolayısıyla $z=-1$. Sigmoid'e koyarsak:

$$p(-1)=\frac{1}{1+e^{-(-1)}}=\frac{1}{1+e}\approx 0{,}269.$$

| Nokta sayısı $N$ | Özellik $x$ | Skor $z$ | Sınıf 1 olasılık tahmini $p$ |
|---:|---:|---:|---:|
| 5 | −1 | −1 | 0,269 |
| 10 | 0 | 1 | 0,731 |
| 15 | 1 | 3 | 0,953 |

![Sol panelde z=2x+1 doğrusu; sağ panelde bunun sigmoid çıktısı ve iki olasılık eşiği.](assets/23-skor-olasilik.svg)

İki panelin de yatay ekseni aynı: $x$. $x=0$'dan yukarı çık: solda $z=1$, sağda $p\approx0{,}731$. Kesikli yatay çizgiler karar eşiklerini gösteriyor. Eşiği değiştirmek olasılık eğrisini değiştirmez.

**Model tahmini ile gerçek sıklığı ayır:** $p=0{,}8$, modelin bu küme için verdiği sayıdır. Bağımsız değerlendirme verisinde 0,8 civarında olasılık verilen kümelerin yaklaşık %80'i gerçekten nesneyse, model o olasılık düzeyinde iyi **kalibre edilmiş (calibrated)** olabilir. Bu örnekteki elle seçilmiş katsayılar için böyle bir iddiamız yok.

## 4. Neden özellikle bu eğri? Olasılığı orana çevir

$0{,}8$ olasılık, sınıf 1'e %80, sınıf 0'a %20 verildiği anlamına gelir. Bunların **oranı (odds)** $0{,}8/0{,}2=4$; yani 4'e 1. Genel olarak oran $p/(1-p)$'dir. $p=0{,}5$ için oran 1, $p<0{,}5$ için 1'den küçük, $p>0{,}5$ için 1'den büyüktür.

Oranın doğal logaritmasını aldığımızda 1, sıfıra gider: $\ln 1=0$. 1'in altındaki oranlar negatif, üstündekiler pozitif olur. Böylece olasılıkların $(0,1)$ aralığından, herhangi bir gerçek değeri alabilen bir **logaritmik orana (log-odds veya logit)** geçeriz.

Lojistik regresyonun model tercihi tam burada:

$$\ln\!\left(\frac{p(x)}{1-p(x)}\right)=wx+b=z.$$

Yani girdiye göre doğrusal değiştiğini varsaydığımız şey **olasılığın kendisi yerine log-odds**. Denklemden olasılığı geri çıkaralım:

$$
\frac{p}{1-p}=e^z
\quad\Longrightarrow\quad
p=e^z(1-p)
\quad\Longrightarrow\quad
p(1+e^z)=e^z
\quad\Longrightarrow\quad
p=\frac{1}{1+e^{-z}}.
$$

Sigmoid, bu varsayımı tersine çevirince ortaya çıktı. Başka olasılık dönüşümleri de mümkündür; lojistik regresyon **log-odds'un doğrusal olduğu** modeli seçer. Örneğin $x$ bir birim artınca log-odds $w$ kadar artar; odds ise $e^w$ ile çarpılır. Olasılık her adımda sabit bir miktar artmaz.

## 5. Olasılıktan sınıf kararına

Karar eşiğimiz (decision threshold) $\tau$ olsun. $p\ge\tau$ ise $\hat y=1$, aksi durumda $\hat y=0$ diyelim. $\hat y$ modelin kararından çıkan sınıf; $y$ ise gerçek etikettir.

**Önce tahmin et:** $N=10$ için $p\approx0{,}731$. Eşik $0{,}50$'den $0{,}80$'e çıkarsa, modelin skoru ve olasılığı ne olur? Sınıf kararı ne olur?

<details>
<summary>Sonucu aç</summary>

Skor 1, olasılık yaklaşık 0,731 olarak kalır. Sınıf kararı 1'den 0'a döner. Eşik, modelin çıktısına uygulanan bir karar kuralıdır. Yalnızca eşiği değiştirmek için modeli tekrar eğitmek gerekmez.

</details>

Sigmoid artan olduğu için $p\ge0{,}50$ ile $z\ge0$ aynı koşuldur. $w=2,b=1$ örneğinde sınır $2x+1=0$, yani $x=-0{,}5$. Genel olarak $0<\tau<1$ ise:

$$p(x)\ge\tau \quad\Longleftrightarrow\quad wx+b\ge\ln\!\left(\frac{\tau}{1-\tau}\right).$$

$\tau=0{,}80$ için sağ taraf $\ln 4\approx1{,}386$. Bu örnekte artık $x\ge(\ln4-1)/2\approx0{,}193$ gerekir. $N$ tam sayı olduğundan ilk eşikte en az **8**, ikinci eşikte en az **11** nokta sınıf 1 kararı verir. Grafikte eğri sürekli çizildi; tam sayılı $N$ için eğri üzerindeki belirli girişler kullanılır.

$0{,}50$ örnek bir eşiktir. Uygulamada yanlış alarm ve kaçırma bedelleri farklı olabilir; eşiği hedefe ve doğrulama verisine göre seçeriz. Testi eşiği ayarlamak için tekrar tekrar kullanmayız.

## 6. Ağırlık ve bias değişince ne olur?

**Grafiğe bakmadan önce:** $w=2,b=1$ ile başla. Önce sadece $w$'yi 4 yap. $x=0$'daki olasılık değişir mi? 0,50 kesişimi nereye gider? Başlangıca dönüp bu kez yalnızca $b$'yi 2 yap: eğriyi hangi yöne kaydırmış olursun?

![Solda bias sabitken üç ağırlık, sağda ağırlık sabitken üç bias. Boş noktalar yüzde 50 kesişimlerini gösteriyor.](assets/23-agirlik-bias.svg)

- **Solda $b=1$ sabit.** $x=0$'da skor $w\cdot0+1=1$, o yüzden üç eğri aynı noktadan geçer. $w=2$'den $w=4$'e çıkınca 0,50 kesişimi $-0{,}50$'den $-0{,}25$'e gider. Pozitif $x$'lerde olasılık büyür, negatif $x$'lerde küçülür. Pozitif ağırlık büyüdükçe sigmoid'in orta bölgesindeki geçiş daha dik görünür.
- **Sağda $w=2$ sabit.** $b=1$'den $b=2$'ye çıkınca her skora 1 eklenir. Bütün sonlu girişlerde $p$ artar, fakat her noktada aynı miktarda artmaz. Aynı skora artık daha küçük bir $x$ ile ulaşıldığı için eğri $0{,}5$ birim sola kayar.

0,50 kesişimi $w\ne0$ için $x=-b/w$. $w<0$ olduğunda $p$, $x$ arttıkça düşer; sınıf 1 kesişimin solunda kalır (eşitlik dâhil). $w=0$ ise $p=\sigma(b)$ bütün girdiler için aynıdır; tek bir kesişim aramayız.

## 7. Birden fazla girdiye geçersek

Nokta sayısının yanına örneğin kümenin uzamsal boyutunu da özellik olarak ekleyebiliriz. [Ders 18'den](../02-ogrenmenin-matematigi/18-cok-girdili-regresyon-ve-matrisler.md) tanıdığımız ağırlıklı toplamı kullanırız: $z=\mathbf w^\top\mathbf x+b$. Burada $\mathbf x$ özellik vektörü, $\mathbf w$ her özelliğin katsayısını içeren vektör ve $\top$ transpoz işaretidir. **Ağırlıklı toplamın rolü aynı: sigmoid'e tek bir skor vermek.**

$\mathbf w\ne\mathbf 0$ ise 0,50 eşiğinde karar sınırı yine $\mathbf w^\top\mathbf x+b=0$. İki özellikte bu bir doğru; dolayısıyla sigmoid eğrisinin S şeklinde olması, modelin özellik uzayında kendi başına eğri bir karar sınırı çizebildiği anlamına gelmez.

## 8. Kısa deney

Sadece Python'un standart kütüphanesi yeterli. Önce ne değişeceğini söyle, sonra $w$, $b$ veya eşiği **birer birer** değiştir. Aşağıdaki parçayı bu küçük örnek skorlarıyla çalıştır:

```python
from math import exp

w, b = 2, 1
threshold = 0.50

for n in (5, 10, 15):
    x = (n - 10) / 5
    z = w * x + b
    p = 1 / (1 + exp(-z))
    label = int(p >= threshold)
    print(f"N={n:2d} | x={x:4.1f} | z={z:4.1f} | p={p:.3f} | sınıf={label}")
```

Başlangıçta sınıflar $0,1,1$. Eşiği $0{,}80$ yapınca sınıflar $0,0,1$; $p$ sütunu aynı kalır.

## 9. Formülü kapat ve hatırla

1. Bir LiDAR kümesi 10 noktalı. Ağırlık 2, bias 1, eşik 0,80. **Özellik → skor → olasılık → karar** adımlarını yaz. Hangi adımda sigmoid kullanıyorsun?
2. Bias 1 sabitken ağırlığı 2'den 4'e çıkarıyorsun. $x=-1$, $x=0$, $x=1$ için olasılıkların hangi yönde değişeceğini hesap makinesi olmadan söyle.
3. İki model de sınıf 1 kararı verdi; birinin olasılığı 0,51, diğerinin 0,99. Gerçek sınıf 0 çıkarsa ikili doğruluk (accuracy) bu iki tekil hatayı ayırt eder mi? Olasılığa bakınca hangi yanlış tahmini daha ağır cezalandırmak istersin?

<details>
<summary>Çözümleri aç</summary>

1. $x=0$, $z=1$, sigmoid ile $p\approx0{,}731$, ardından eşik nedeniyle $\hat y=0$.
2. Skor değişimi $2x$. Negatif girişte skor ve olasılık düşer; $x=0$'da aynı kalır; pozitif girişte ikisi de artar.
3. Doğruluk ikisini de yanlış sayar. 0,99 veren model gerçekleşen sınıf 0'a yalnızca 0,01 ayırdığı için onun hatasını daha ağır cezalandırmak isteyebiliriz. **Bu farkı gören kaybı sonraki derste kuracağız.**

</details>

**Dersin bağlantısı:** [Ders 21'de](../02-ogrenmenin-matematigi/21-olasiliksal-yorum-ve-belirsizlik.md) 0/1 etiketin koşullu ortalamasının sınıf 1'in koşullu olasılığı olduğunu görmüştük. Burada o olasılığa bir model verdik. Sırada **24 — Bernoulli olabilirliği ve ikili çapraz entropi**: Model gerçekleşen sınıfa çok az olasılık verdiyse bunun eğitim kaybına nasıl yansıdığını çıkaracağız.

**Ek okuma:** [Stanford CS229 — Classification and Logistic Regression](https://cs229.stanford.edu/notes_archive/cs229-notes1.pdf), §5'in sigmoid ile başlayan kısmı ve §9.2. Kaynak bias'ı sabit bir giriş üzerinden vektörün içine alır; burada $b$'yi ayrı yazdık.

[Önceki ders](../02-ogrenmenin-matematigi/22-bolum-tekrari-ve-uctan-uca-uygulama.md) · [Bölüm dizini](README.md)
