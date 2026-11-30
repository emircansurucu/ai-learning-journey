# Ders 20 — Özellik ölçekleme, Ridge/Lasso ve düzenlileştirme

[Bölüm girişine dön](README.md) · [Önceki ders: Matrislerle en küçük kareler](19-matrislerle-en-kucuk-kareler.md)

**Ana soru:** Girdilerin ölçekleri ve katsayılara eklediğimiz cezalar, öğrenilen modeli nasıl değiştirir?

19. derste birbirine bağımlı özelliklerin katsayıları ayırmayı zorlaştırabildiğini gördük. Bu derste önce özellikleri karşılaştırılabilir bir sayısal ölçeğe taşıyacak, sonra veri uyumuna katsayı cezası ekleyeceğiz. Ridge ve Lasso'nun farkını aynı küçük veri üzerinde elle hesaplayacağız.

**Ders sonunda:** Standartlaştırmayı uygulayabilecek; ölçekli ve fiziksel katsayıları birbirine çevirebilecek; veri kaybı ile toplam eğitim amacını ayırabilecek; Ridge ve Lasso çözümlerini basit bir örnekte bulabilecek ve ceza gücünün nasıl seçileceğini açıklayabileceksin.

**Ön koşul:** [15. ders](15-kayip-fonksiyonu.md), [18. ders](18-cok-girdili-regresyon-ve-matrisler.md) ve [19. ders](19-matrislerle-en-kucuk-kareler.md). Bu ders uzun görünüyorsa 1–4, 5–9 ve 10–13 başlıklarını üç ayrı çalışma adımı olarak okuyabilirsin.

## 1. Önceki örnek ve ölçek sorunu

Aynı sentetik eğitim verisini kullanalım:

| $i$ | Gerilim $x_1$ (V) | $20$ °C'ye göre sıcaklık farkı $x_2$ (°C) | Basınç $y$ (kPa) |
|---:|---:|---:|---:|
| $1$ | $1$ | $0$ | $30$ |
| $2$ | $2$ | $0$ | $52$ |
| $3$ | $1$ | $10$ | $35$ |
| $4$ | $2$ | $10$ | $55$ |

Önceki en küçük kareler çözümü:

$$
\hat y=21x_1+0{,}4x_2+9{,}5
$$

Gerilim katsayısı $21$ kPa/V, sıcaklık farkı katsayısı $0{,}4$ kPa/°C'dir.

Gerilimi milivoltla yazarsak $x_1'=1000x_1$ olur. Aynı fiziksel tahmini korumak için katsayı $21/1000=0{,}021$ kPa/mV olur. Katsayı küçüldü, tahmin aynı kaldı.

Bu nedenle **ham katsayı büyüklüğü, birimden bağımsız bir özellik önemi değildir**. Katsayı büyüklüklerine ceza ekleyeceksek hangi koordinatlarda çalıştığımızı belirlemeliyiz.

Ölçek ayrıca gradyan inişini de etkiler: ağırlık gradyanında girişle çarpılan artıklar bulunur. Çok farklı giriş ölçekleri, tek öğrenme hızıyla dengeli adımlar atmayı zorlaştırabilir.

## 2. Standartlaştırma: ortalamayı çıkar, ölçeğe böl

**Özellik ölçekleme (feature scaling)**, girişlerin sayısal gösterimini değiştirmektir. Burada **standartlaştırma (standardization)** kullanacağız:

$$
z_j^{(i)}=\frac{x_j^{(i)}-\mu_j}{s_j}
$$

| Sembol | Anlamı |
|---|---|
| $i$ | Örnek numarası |
| $j$ | Özellik numarası |
| $\mu_j$ | Özelliğin eğitim ortalaması |
| $s_j$ | Özelliğin eğitim standart sapması |
| $z_j^{(i)}$ | Dönüştürülmüş özellik |

Standart sapma, değerlerin ortalama çevresindeki yayılımını ölçer. Bu derste, NumPy ve StandardScaler'ın varsayılanıyla uyumlu olarak:

$$
\mu_j=\frac1n\sum_i x_j^{(i)},
\qquad
s_j=\sqrt{\frac1n\sum_i(x_j^{(i)}-\mu_j)^2}
$$

kullanıyoruz. Bazı istatistiksel hesaplarda payda $n-1$ seçilir; burada ölçekleme için $n$ kullanıyoruz.

Gerilim için:

$$
\mu_1=\frac{1+2+1+2}{4}=1{,}5
$$

$$
s_1=\sqrt{\frac{4\cdot0{,}5^2}{4}}=0{,}5
$$

Sıcaklık farkı için:

$$
\mu_2=5,\qquad
s_2=\sqrt{\frac{4\cdot5^2}{4}}=5
$$

Böylece:

| Örnek | $z_1$ | $z_2$ |
|---:|---:|---:|
| $1$ | $-1$ | $-1$ |
| $2$ | $1$ | $-1$ |
| $3$ | $-1$ | $1$ |
| $4$ | $1$ | $1$ |

Örneğin üçüncü satırda $(1-1{,}5)/0{,}5=-1$ ve $(10-5)/5=1$ olur. Birimi aynı olan farkı aynı birimdeki standart sapmaya böldüğümüz için $z$ değerleri birimsizdir.

![Ham özellikler ve eğitim verisiyle standartlaştırılmış gösterimleri](assets/20-olcekleme.svg)

İki panelde aynı dört örnek vardır. Hedefler değişmedi; girişlerin koordinatları değişti. Her sütunun eğitim ortalaması sıfır, bu tanımla varyansı birdir.

**Standartlaştırmak veriyi normal dağılımlı yapmaz.** Buradaki iki değerli sütunlar, dönüşümden sonra da iki değerli kalır. Ayrıca birbirine bağımlı özellikleri otomatik olarak bağımsız yapmaz.

Bir sütun sabitse $s_j=0$ olur; sıfıra bölünmez. Böyle bir sütunun ayrı bilgi taşımadığını incelemeli, uygun biçimde çıkarmalı veya sabit ölçek kuralı kullanmalıyız. StandardScaler sabit sütunda ölçek çarpanını $1$ alır.

## 3. Yeni koordinatlarda aynı tahmin

Ölçekli modelin katsayılarına $v_1,v_2$, bias'ına $c$ diyelim:

$$
\hat y=v_1z_1+v_2z_2+c
$$

$z_j=(x_j-\mu_j)/s_j$ ifadesini açınca:

$$
w_j=\frac{v_j}{s_j},
\qquad
b=c-\sum_j\frac{v_j\mu_j}{s_j}
$$

Tersine $v_j=w_js_j$ ve $c=b+\sum_jw_j\mu_j$ olur.

Önceki modelimiz için:

$$
v_1=21\cdot0{,}5=10{,}5,\qquad
v_2=0{,}4\cdot5=2
$$

$$
c=9{,}5+21\cdot1{,}5+0{,}4\cdot5=43
$$

Yani:

$$
\boxed{\hat y=10{,}5z_1+2z_2+43}
$$

İlk örneği kontrol edelim: $-10{,}5-2+43=30{,}5$ kPa. Önceki tahminle aynı.

Bias serbestken ve ceza yokken bu tersine çevrilebilir dönüşüm, temsil edebildiğimiz doğrusal tahminleri değiştirmez. **Ceza eklediğimizde ise hangi katsayılara ceza uygulandığı önem kazanır.**

$\mu$ ve $s$ yalnızca eğitimden öğrenilir. Doğrulama, test ve yeni ölçümlere aynı değerler uygulanır; bu kümeler için tekrar ortalama öğrenilmez. Veri sızıntısı kurallarını burada da koruyoruz.

## 4. Düzenlileştirme ne ekliyor?

**Düzenlileştirme (regularization)**, veri kaybına modelin bazı davranışlarını sınırlayan ek bir ceza koymaktır. Burada katsayıların sayısal büyüklüğünü sınırlayacağız.

$$
J=\text{veri terimi}+\text{ceza terimi}
$$

$J$, eğitimde azaltacağımız **toplam amaç fonksiyonu (objective function)**dur. Veri uyumunu tek başına ölçen MSE ile aynı sayı değildir.

Bu derste veri terimini MSE'nin yarısı seçiyoruz:

$$
\frac1{2n}\sum_i(\hat y^{(i)}-y^{(i)})^2
$$

$1/2$ katsayısı türev hesabını sadeleştirir. Ceza yokken optimumu değiştirmez. Ceza varken veri teriminin ölçeğiyle ceza katsayısının birlikte tanımlanması gerekir.

Örneklerde hedefi kPa olarak bırakıyor, girişleri standartlaştırıyoruz. $v_j$ katsayılarının birimi bu nedenle kPa'dır. Ceza gücünün birimi ve sayısal anlamı kullanılan tanıma bağlıdır; bütün hesapları burada belirtilen sabit birimlerde yapacağız.

## 5. Ridge: katsayı karelerine ceza

**Ridge regresyonu**, katsayıların kareler toplamını cezalandırır:

$$
\boxed{
J_R(\mathbf v,c)=
\frac1{2n}\sum_i
(\mathbf v^\top\mathbf z^{(i)}+c-y^{(i)})^2
+\frac\lambda2\sum_jv_j^2}
$$

$\mathbf v$ ağırlık vektörü, $\lambda\geq0$ ceza gücüdür; “lambda” diye okunur. $\sum_jv_j^2$ ifadesine karesel **L2 cezası** da denir.

Bu derste **bias $c$'yi cezalandırmıyoruz**. Böylece sırf hedefin sıfırdan uzak bir ortalaması var diye ceza oluşmaz.

- $\lambda=0$: Ceza yok; en küçük kareler problemi.
- $\lambda>0$: Katsayı büyüklükleri de amaç fonksiyonuna katkı yapar.
- Çok büyük ceza: Model değişimleri yeterince takip edemeyip yetersiz uyuma gidebilir.

Amaç yalnızca en küçük eğitim hatası değildir. Bir miktar eğitim uyumundan vazgeçip daha kararlı veya yeni veride daha başarılı bir model elde etmeyi hedefleyebiliriz. **Bu iyileşme garanti değildir; ayrı veride ölçülmelidir.**

Ridge bütün ağırlıklara pozitif karesel ceza verdiğinde, eğitim sütunları bağımlı olsa da katsayı çözümünü tekleştirebilir. Bu, veride eksik olan fiziksel bilgiyi geri getirmez; seçtiğimiz cezayla bir çözümü tercih eder.

## 6. Lasso: katsayı mutlak değerlerine ceza

**Lasso**, aynı kareli veri terimine L1 cezası ekler:

$$
\boxed{
J_L(\mathbf v,c)=
\frac1{2n}\sum_i
(\mathbf v^\top\mathbf z^{(i)}+c-y^{(i)})^2
+\lambda\sum_j|v_j|}
$$

Burada da bias cezasızdır. Veri terimi hâlâ kareli hatadır. **Lasso kullanmak, veri kaybını MAE yapmak değildir**; mutlak değer katsayılara uygulanır.

Ridge katsayıları genellikle sıfıra doğru küçültür. Lasso ise bazı katsayıları tam sıfır yapabilir. Çok sayıda sıfır içeren katsayı düzenine **seyreklik (sparsity)** denir.

Bir katsayının sıfır çıkması, o özelliğin doğada etkisiz olduğunu kanıtlamaz. Ceza gücü, veri sayısı, gürültü ve diğer özelliklerle benzer bilgi taşıması sonucu etkiler. Bağımlı sütunlarda Lasso çözümünün tekliği de her zaman garanti değildir.

## 7. Bu dört örnekte çözüm neden kolay?

Standartlaştırılmış sütunlarımız için:

$$
\frac1n\sum_i z_1^{(i)}z_2^{(i)}=0,\qquad
\frac1n\sum_i(z_j^{(i)})^2=1
$$

İlk toplamda $1-1-1+1=0$ olur. Sütunlar **dik (orthogonal)**, kendi kare ortalamaları birdir. Bu özel düzen, iki katsayının hesabını ayırabilmemizi sağlar. Standartlaştırma her veri kümesinde dik sütunlar üretmez.

Sütunların ortalaması sıfır ve bias cezasız olduğundan optimum $c$, hedef ortalamasıdır:

$$
c=\bar y=\frac{30+52+35+55}{4}=43
$$

Hedef ortalamadan sapmaları $-13,9,-8,12$ olur. Cezasız katsayılar:

$$
a_1=\frac{13+9+8+12}{4}=10{,}5
$$

$$
a_2=\frac{13-9-8+12}{4}=2
$$

$a_j$, bu özel örnekte cezasız katsayının kısa adıdır; yeni bir parametre ailesi değildir.

Kareli veri terimini açıp düzenleyince:

$$
\frac1{2n}\sum_i(\hat y^{(i)}-y^{(i)})^2
=
\frac18+
\frac12(v_1-10{,}5)^2+
\frac12(v_2-2)^2
$$

Sabit $1/8$, cezasız MSE $0{,}25$'in yarısıdır. Çapraz terimler sütunların dikliği nedeniyle kaybolur.

Böylece her katsayı için ayrı bir küçük problem çözüyoruz. Aşağıdaki basit çözümler **bu dik sütun düzenine özeldir**; genel veride doğrudan her katsayıya uygulanamaz.

## 8. Ridge hesabını elle yapalım

Tek katsayı için değişen kısım:

$$
q_R(v)=\frac12(v-a)^2+\frac\lambda2v^2
$$

Türevi:

$$
q_R'(v)=(v-a)+\lambda v
$$

Sıfıra eşitlersek $(1+\lambda)v=a$:

$$
\boxed{v_R=\frac{a}{1+\lambda}}
$$

$\lambda=1$ seçelim:

$$
v_1=\frac{10{,}5}{2}=5{,}25,\qquad
v_2=\frac22=1
$$

Bias yine $43$. İlk örnekte tahmin:

$$
\hat y=-5{,}25-1+43=36{,}75
$$

Eski $30{,}5$ tahmininden farklıdır. Eğitim hatası artabilir; ceza küçülmüştür.

Ham birimlere dönersek:

$$
w_1=5{,}25/0{,}5=10{,}5,\qquad w_2=1/5=0{,}2
$$

$$
b=43-10{,}5\cdot1{,}5-0{,}2\cdot5=26{,}25
$$

Aynı Ridge modeli artık $\hat y=10{,}5x_1+0{,}2x_2+26{,}25$ biçimindedir. Ölçekli model bias'ı $c$ ile ham model bias'ı $b$'yi karıştırmamalıyız.

## 9. Lasso neden sıfır üretebiliyor?

Tek katsayı için:

$$
q_L(v)=\frac12(v-a)^2+\lambda|v|
$$

Bizim $a$ değerlerimiz pozitiftir. $v>0$ bölgesinde türev $v-a+\lambda$ olur; aday çözüm $v=a-\lambda$'dır. Bu değer pozitif kalmıyorsa minimum sıfıra gelir. Negatif tarafta da kontrol edildiğinde bu pozitif $a$ örneği için:

$$
\boxed{v_L=\max(a-\lambda,0)}
$$

$\max$, büyük olan sayıyı seçer. Mutlak değerin sıfırda normal türevi yoktur; orada tek bir türevi sıfıra eşitlemek yerine iki taraftaki davranışı değerlendiriyoruz. Negatif $a$ durumunda benzer biçimde katsayının büyüklüğü azaltılır, işareti korunur veya katsayı sıfır olur.

$\lambda=2$ için:

$$
v_1=\max(10{,}5-2,0)=8{,}5
$$

$$
v_2=\max(2-2,0)=0
$$

Model $\hat y=8{,}5z_1+43$ olur. Bu ceza altında sıcaklık özelliği tahmine katkı vermiyor.

![Tek katsayı için veri terimi, ceza ve toplam amaç](assets/20-veri-ve-ceza.svg)

Burada yalnızca $a=10{,}5$ bileşeninin katkısını gösteriyoruz; diğer bileşen ve sabit terim grafiğe eklenmedi. Gri kesikli eğri veri terimi, turuncu ceza, mavi toplamdır. Siyah noktalar toplamın minimumudur.

Aynı sayısal $\lambda=2$, Ridge ve Lasso'da aynı miktarda küçülme demek değildir. Ceza biçimleri ve katsayının ölçeği farklıdır; her yöntemin ceza gücü ayrıca seçilir.

![Ceza gücüne karşı Ridge ve Lasso katsayıları](assets/20-ridge-lasso-yollari.svg)

Bu grafikler aynı dört örneğin **hesaplanmış** çözümleridir. Lasso'da sıcaklık katsayısı $\lambda=2$'de sıfıra iner. Ridge'de bu özel örneğin pozitif katsayıları sonlu lambda ile sıfır olmaz.

Gerçek veride sütunlar ilişkiliyse yollar daha karmaşık olabilir. Bütün katsayıların her lambda artışında tek tek monoton azalacağını genel kural saymıyoruz.

## 10. Eğitim kaybı ile toplam amaç aynı şey değil

Tekrar Ridge $\lambda=1$ çözümüne bakalım. Katsayılar $5{,}25$ ve $1$ olduğunda:

$$
\text{MSE}=0{,}25+(5{,}25-10{,}5)^2+(1-2)^2
=28{,}8125
$$

Yarım MSE $14{,}40625$ olur. Ceza:

$$
\frac12(5{,}25^2+1^2)=14{,}28125
$$

Toplam amaç:

$$
J_R=28{,}6875
$$

Cezasız katsayıları aynı $\lambda=1$ amacında değerlendirirsek:

$$
J_R=\frac{0{,}25}{2}
+\frac{10{,}5^2+2^2}{2}
=57{,}25
$$

Ridge çözümü **toplam amacı azalttı**, fakat MSE arttı. Bir hata yok; azaltılmasını istediğimiz sayı değişmişti.

Farklı lambda değerlerinin toplam amaçlarını en küçüğünü seçmek için doğrudan karşılaştırmayız: her lambda başka bir amaç tanımlar. Lambda'yı doğrulama verisindeki, uygulamayla uyumlu tahmin ölçütüyle seçeriz.

### Ceza mı, adım mı?

Formüllere bakmadan ayır: Eğitim verisi ve mevcut katsayılar aynı. Önce yalnızca Ridge cezasının gücünü iki katına çıkarıyorsun. Sonra başlangıca dönüp yalnızca gradyan inişinin öğrenme hızını iki katına çıkarıyorsun. Hangi durumda **azaltmak istediğin sayı**, hangi durumda **bir sonraki adım** değişir?

<details>
<summary>Görevleri aç</summary>

$\lambda$ artarsa ceza teriminin ağırlığı büyür; aynı katsayılarda tahminler ve MSE değişmese de, katsayıların normu sıfır değilse toplam amaç büyür. Yeniden eğitirsek seçilen katsayılar değişebilir. $\eta$ ise [Ders 16'daki](16-gradyan-inisi.md) öğrenme hızıdır: aynı amaç ve aynı noktada bir sonraki adımı ayarlar. [Ders 22'de](22-bolum-tekrari-ve-uctan-uca-uygulama.md) Ridge için $\lambda=0{,}01$, $0{,}1$ ve $1$ adaylarının doğrulama MSE'lerini bul; en büyük cezanın en iyi doğrulama sonucu olup olmadığını kontrol et.

</details>

## 11. Genel matris biçimi ve ölçeğin önemi

Bias dahil standartlaştırılmış matris $\tilde{\mathbf Z}$, parametre vektörü $\boldsymbol\beta=(v_1,v_2,c)^\top$ olsun. Ridge için:

$$
(\tilde{\mathbf Z}^\top\tilde{\mathbf Z}
+n\lambda\mathbf D)\hat{\boldsymbol\beta}
=\tilde{\mathbf Z}^\top\mathbf y
$$

Burada:

$$
\mathbf D=
\begin{bmatrix}
1&0&0\\0&1&0\\0&0&0
\end{bmatrix}
$$

İlk iki köşegen elemanı ağırlıkları cezalandırır; son sıfır bias'ı cezasız bırakır. Bu biçim 19. dersteki normal denklemlerin ceza eklenmiş hâlidir. Kodda yine ters matris oluşturmak zorunda değiliz.

Aynı ceza ham katsayılara uygulansaydı farklı bir tercih yapardık. Çünkü $v_j=w_js_j$:

$$
\sum_jv_j^2=\sum_js_j^2w_j^2
$$

Standartlaştırılmış Ridge, ham katsayılara ölçekle ağırlıklandırılmış bir ceza uygular. Böylece birimi keyfî değiştirmenin doğrudan ham katsayı cezasını değiştirmesi sorununu azaltırız. Fiziksel önbilgiye dayalı farklı ölçek veya ceza tercihleri de mümkündür.

## 12. Doğru eğitim sırası ve kısa kod

İzleyeceğimiz sıra:

1. Veriyi probleme uygun biçimde eğitim, doğrulama ve teste ayır.
2. Her aday lambda için ölçekleyiciyi yalnızca ilgili eğitim bölümünde öğren.
3. Eğitim verisini dönüştürüp modeli eğit.
4. Doğrulamayı aynı dönüşümle değerlendir; lambda'yı seç.
5. Son modeli ve dönüşümü sabitleyip ayrı testte raporla.

Çapraz doğrulamada ölçekleyici her eğitim katında yeniden öğrenilir. **Pipeline**, dönüşüm ve modeli aynı işlem zincirinde tutarak bu düzeni korumaya yardımcı olur.

Aşağıdaki kısa kod yalnızca elle bulduğumuz sonuçları doğrular. Lambda seçimi veya test değerlendirmesi yapmıyoruz:

```python
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge, Lasso

X = np.array([[1., 0.], [2., 0.], [1., 10.], [2., 10.]])
y = np.array([30., 52., 35., 55.])
n = len(y)

ridge = make_pipeline(
    StandardScaler(),
    Ridge(alpha=n * 1.0)  # bu dersteki lambda = 1
)
lasso = make_pipeline(
    StandardScaler(),
    Lasso(alpha=2.0, max_iter=10000, tol=1e-12)
)

ridge.fit(X, y)
lasso.fit(X, y)

print(ridge[-1].coef_, ridge[-1].intercept_)
print(lasso[-1].coef_, lasso[-1].intercept_)
# Ridge: [5.25, 1.0], bias 43
# Lasso: [8.5, 0.0], bias 43

np.testing.assert_allclose(ridge[-1].coef_, [5.25, 1.0])
np.testing.assert_allclose(lasso[-1].coef_, [8.5, 0.0], atol=1e-9)
```

Kütüphanedeki Ridge amacı kareler toplamı artı $\alpha$ çarpı katsayı kareleridir. Bizim amacı $2n$ ile çarpınca **$\alpha=n\lambda$** elde edilir. Lasso'nun amacı burada kullandığımızla aynı normalizasyonda olduğu için **$\alpha=\lambda$** olur.

Kütüphane adındaki aynı “alpha” sayısını iki yönteme vermek, bizim tanımlarımızda aynı lambda anlamına gelmez. Formüldeki toplam, ortalama ve $1/2$ çarpanlarını kontrol etmeliyiz.

## 13. Anlama kontrolü ve sınırlar

1. $x_1=2$ V, $x_2=10$ °C için standartlaştırılmış giriş nedir?
2. Bu örnekte Ridge $\lambda=2$ ve Lasso $\lambda=2$ katsayıları nedir?
3. Lasso'nun sıcaklık katsayısını sıfır yapması sıcaklığın etkisiz olduğunu kanıtlar mı?
4. Test verisinin ortalamasını kullanarak standartlaştırmak neden sakıncalıdır?

<details>
<summary>Çözümleri aç</summary>

1. $z_1=(2-1{,}5)/0{,}5=1$, $z_2=(10-5)/5=1$.
2. Ridge: $v_1=10{,}5/3=3{,}5$, $v_2=2/3$. Lasso: $v_1=8{,}5$, $v_2=0$. Bias ikisinde de $43$.
3. Hayır. Bu veri ve ceza tercihinde o katkı kullanılmamıştır. Gerçek fiziksel etki veya yeni verideki başarı ayrıca incelenmelidir.
4. Dönüşüm değerleri testten bilgi taşır ve bağımsız değerlendirmeyi bozar. Eğitimde öğrenilen ortalama ve ölçek kullanılmalıdır.

</details>

Ölçekleme ve düzenlileştirme kötü veriyi, eksik önemli özellikleri veya değişmiş çalışma koşullarını kendiliğinden düzeltmez. Çok güçlü ceza yetersiz uyuma yol açabilir. Küçük katsayılar da tek başına doğru fiziksel model anlamına gelmez.

## Kaynak ve sonraki adım

Ana okuma: [scikit-learn — Linear Models](https://scikit-learn.org/stable/modules/linear_model.html), **Ridge regression** ve **Lasso** başlıkları. Amaç fonksiyonlarının normalizasyonuna ve katsayı cezasına odaklan.

Ölçekleme: [scikit-learn — Standardization](https://scikit-learn.org/stable/modules/preprocessing.html#standardization-or-mean-removal-and-variance-scaling). Bu dersteki veriler, çözümlü hesaplar ve grafikler ayrıca hazırlanmıştır.

[21. ders okumaya hazır](21-olasiliksal-yorum-ve-belirsizlik.md). [22 — Bölüm tekrarı ve uçtan uca uygulama da okumaya hazır](22-bolum-tekrari-ve-uctan-uca-uygulama.md). **02 bölümünün içerikleri tamamlandı.** Sıradaki bölüm 03 — Klasik makine öğrenmesi.

[Önceki ders: Matrislerle en küçük kareler](19-matrislerle-en-kucuk-kareler.md) · [Bölüm girişine dön](README.md)

**Sonraki ders:** [Ders 21 — Regresyonun olasılıksal yorumu ve belirsizlik](21-olasiliksal-yorum-ve-belirsizlik.md).
