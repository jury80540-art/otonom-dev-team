# Gereksinim Belgesi — Görev Yönetimi REST API'si

**Proje:** task-manager-api
**Kaynak istek:** "Görev ekleme, listeleme, tamamlama ve silme özellikleri olan bir REST API'si"
**Hazırlayan:** Product Owner
**Tarih:** 2026-08-18

## Özet

Kullanıcı, görevlerini (task) yönetebileceği bir REST API istemektedir. Dört temel yetenek talep edilmiştir: görev **ekleme**, **listeleme**, **tamamlama** ve **silme**. Bu belge, bu yetenekleri kullanıcı hikayesi ve kabul kriteri düzeyinde tanımlar. HTTP metodu, route ismi, veri modeli, depolama teknolojisi gibi teknik tasarım kararları bilinçli olarak **dışarıda bırakılmıştır** — bunlar Sistem Mimarı'nın sorumluluğundadır.

## Kullanıcı Hikayeleri

### 1. Görev Oluşturma

Kullanıcı olarak, bir başlık girerek yeni bir görev oluşturabilmeliyim ki yapmam gereken işleri kaydedebileyim.

**Kabul kriterleri:**
- Başlığı boş veya yalnızca boşluk karakterlerinden oluşan bir görev oluşturulamamalı; kullanıcı anlamlı bir hata almalı.
- Yeni oluşturulan bir görev varsayılan olarak "tamamlanmadı" durumunda başlamalı.
- Sistem her yeni göreve benzersiz bir kimlik (id) atamalı.
- Görev başarıyla oluşturulduğunda kullanıcı, oluşturulan görevin bilgilerini (en azından id ve başlık) görebilmeli.

### 2. Görev Listeleme

Kullanıcı olarak, sistemde kayıtlı tüm görevleri listeleyebilmeliyim ki genel durumu bir bakışta görebileyim.

**Kabul kriterleri:**
- Hiç görev yoksa boş bir liste dönmeli; bu bir hata durumu olarak değerlendirilmemeli.
- Listede her görev için en azından kimlik, başlık ve tamamlanma durumu yer almalı.
- Liste, varsayılan olarak hem tamamlanmış hem tamamlanmamış görevlerin tümünü içermeli.

### 3. Görev Tamamlama

Kullanıcı olarak, bir görevi tamamlandı olarak işaretleyebilmeliyim ki hangi işleri bitirdiğimi takip edebileyim.

**Kabul kriterleri:**
- Var olmayan bir kimlikle görev tamamlama denendiğinde kullanıcı anlamlı bir "bulunamadı" hatası almalı; sistem çökmemeli.
- Zaten tamamlanmış bir görev tekrar tamamlanmak istendiğinde sistem hata vermemeli, görev "tamamlandı" durumunda kalmaya devam etmeli (idempotent davranış — bkz. Varsayım).
- Tamamlama işlemi, görevi tekrar "tamamlanmadı" durumuna geri döndürmemeli (geri alma bu istekte talep edilmemiştir).

### 4. Görev Silme

Kullanıcı olarak, artık ihtiyacım olmayan bir görevi silebilmeliyim ki listem güncel ve anlamlı kalsın.

**Kabul kriterleri:**
- Var olmayan bir kimlikle silme denendiğinde kullanıcı anlamlı bir "bulunamadı" hatası almalı; sistem çökmemeli.
- Silinen bir görev, sonraki listeleme işlemlerinde artık görünmemeli.
- Silme işlemi kalıcıdır ve geri alınamaz (çöp kutusu / geri yükleme bu istekte talep edilmemiştir).

### Sistem Geneli Kabul Kriterleri

- Sistem, her görevi kendi benzersiz kimliğiyle ayırt etmeli; görevler birbirine karıştırılmamalı.
- Geçersiz veya bozuk bir istek gövdesi gönderildiğinde sistem anlamlı bir hata döndürmeli; sessizce yok saymamalı ya da çökmemeli.

## Varsayımlar

> Kullanıcı isteği bu noktalarda açık değildi; aşağıdaki en makul seçimler varsayım olarak işaretlenmiştir.

1. **Varsayım:** Başlık dışında açıklama, son tarih, öncelik gibi ek alanlar bu istekte açıkça talep edilmemiştir; bu tür alanlar varsa opsiyoneldir, MVP kapsamında zorunlu değildir.
2. **Varsayım:** Kimlik doğrulama / yetkilendirme kapsam dışıdır; sistem tek kullanıcılı gibi davranacaktır (giriş/login akışı yok).
3. **Varsayım:** Kalıcı bir veritabanı açıkça istenmemiştir; verinin nasıl saklanacağı (bellek-içi veya kalıcı) teknik bir karardır ve Sistem Mimarı'na bırakılmıştır.
4. **Varsayım:** Listeleme için sayfalama, filtreleme veya sıralama açıkça talep edilmemiştir; bu nedenle MVP kapsamına dahil edilmemiştir.
5. **Varsayım:** Zaten tamamlanmış bir görevin tekrar tamamlanması hata değil, idempotent (durumu değiştirmeyen, hatasız) bir işlem olarak ele alınacaktır.

## Kapsam Dışı

1. Kullanıcı girişi / kimlik doğrulama / yetkilendirme.
2. Kalıcı veritabanı entegrasyonu zorunluluğu (bellek-içi çözüm yeterli kabul edilir).
3. Görev güncelleme (başlık, açıklama vb. alanları sonradan değiştirme) — istekte talep edilmemiştir.
4. Silinen bir görevi geri yükleme veya tamamlanmış bir görevi "tamamlanmadı" durumuna geri alma.
5. Sayfalama, filtreleme, sıralama, arama.
6. Çoklu kullanıcı desteği veya görevlerin kullanıcılara atanması.
7. Bildirim, hatırlatma veya e-posta entegrasyonu.

---

```json
{
  "ozellikler": [
    "görev oluşturma",
    "görev listeleme",
    "görev tamamlama",
    "görev silme"
  ],
  "kabul_kriterleri": [
    "Başlığı boş veya yalnızca boşluk karakterlerinden oluşan bir görev oluşturulamaz, kullanıcı anlamlı bir hata alır",
    "Yeni oluşturulan görev varsayılan olarak 'tamamlanmadı' durumunda başlar",
    "Sistem her yeni göreve benzersiz bir kimlik (id) atar",
    "Görev başarıyla oluşturulduğunda kullanıcı, oluşturulan görevin bilgilerini (en azından id ve başlık) görebilir",
    "Hiç görev yoksa görev listesi boş döner, bu bir hata durumu değildir",
    "Listede her görev için en azından kimlik, başlık ve tamamlanma durumu yer alır",
    "Liste varsayılan olarak hem tamamlanmış hem tamamlanmamış görevlerin tümünü içerir",
    "Var olmayan bir görevi tamamlamaya çalışan kullanıcı anlamlı bir 'bulunamadı' hatası alır",
    "Zaten tamamlanmış bir görev tekrar tamamlanmaya çalışıldığında sistem hata vermez, görev 'tamamlandı' durumunda kalır",
    "Tamamlama işlemi görevi tekrar 'tamamlanmadı' durumuna geri döndürmez",
    "Var olmayan bir görevi silmeye çalışan kullanıcı anlamlı bir 'bulunamadı' hatası alır",
    "Silinen bir görev sonraki listeleme işlemlerinde artık görünmez",
    "Silme işlemi kalıcıdır ve geri alınamaz",
    "Sistem her görevi kendi benzersiz kimliğiyle ayırt eder, görevler birbirine karışmaz",
    "Geçersiz veya bozuk bir istek gövdesi gönderildiğinde sistem anlamlı bir hata döner, çökmez"
  ],
  "varsayimlar": [
    "Başlık dışındaki ek alanlar (açıklama, son tarih, öncelik vb.) opsiyoneldir ve MVP kapsamında zorunlu değildir",
    "Kimlik doğrulama/yetkilendirme kapsam dışıdır, sistem tek kullanıcılı gibi davranır",
    "Verinin kalıcı mı yoksa bellek-içi mi saklanacağı Sistem Mimarı'nın teknik kararına bırakılmıştır",
    "Sayfalama, filtreleme veya sıralama MVP kapsamına dahil değildir",
    "Zaten tamamlanmış bir görevin tekrar tamamlanması hata değil, idempotent bir işlem olarak ele alınır"
  ],
  "kapsam_disi": [
    "kullanıcı girişi/kimlik doğrulama",
    "kalıcı veritabanı zorunluluğu (in-memory yeterli)",
    "görev güncelleme (başlık/açıklama değiştirme)",
    "silinen görevi geri yükleme veya tamamlanmayı geri alma",
    "sayfalama, filtreleme, sıralama, arama",
    "çoklu kullanıcı desteği / görev atama",
    "bildirim, hatırlatma, e-posta entegrasyonu"
  ]
}
```
