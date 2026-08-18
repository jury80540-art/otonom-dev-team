# Otonom Dev Team

YZL 456 — Ajan Orkestrasyonu ve Multimodal Sistemler, bitirme projesi.

## Bu proje nedir?

Beş uzman LLM ajanının (**Product Owner, Sistem Mimarı, Coder, QA/Tester, Code Reviewer**) statik if/else değil, **dinamik multi-agent orkestrasyon** ile birlikte çalışarak, doğal dilde verilen bir REST API isteğini uçtan uca inşa ettiği otonom bir sistem. Kod, Code Reviewer onaylayana kadar **kendi kendini test edip düzelterek** bir döngüde ilerler; koordinatör bir sonraki adıma her seferinde Reviewer'ın yapılandırılmış kararını okuyarak, kendi gerekçesiyle karar verir — sabit kodlanmış bir kural zinciri yoktur.

Demo hedefi: basit bir **Görev (Task) Yönetimi REST API'si** (FastAPI + pytest) — QA/Reviewer kararının öznel bir LLM görüşü değil, **objektif ölçülebilir** (testler geçti mi, lint temiz mi) bir sonuç olması için özellikle seçildi.

## Mimari — bir bakışta

```
kullanıcı ─▶ /dev-team "istek" ─▶ Koordinatör (.claude/commands/dev-team.md)
                                        │
                    ┌───────────────────┼────────────────────────────────┐
                    ▼                   ▼                                ▼
            product-owner ──▶ sistem-mimari ──▶ coder ──▶ qa-tester ──▶ code-reviewer
                    ▲                   ▲            ▲                       │
                    │                   │            └───── reddedildi ──────┤
                    └── kaynak:gereksinim    kaynak:mimari                   │
                                                                    onaylandı ▼
                                                                          TESLİM
```

Tüm ajanlar `state/state.json` (**paylaşılan durum / blackboard**) üzerinden koordine olur; birbirleriyle doğrudan konuşmazlar. Bu, [myskillos.com/learn](https://www.myskillos.com/learn) üzerinde doğrulanan gerçek koordinasyon modeliyle birebir örtüşüyor (bkz. `.myskillos/NOTE.md`).

## Çalıştırma — sadece Docker (host'a hiçbir şey kurulmaz)

Ön koşul: Docker Desktop açık olmalı. Python/pip/pytest **host makinede kurulu olmak zorunda değildir.**

```bash
# 1) İmajı bir kez oluştur
docker compose build

# 2) Orkestrasyonu başlat (Claude Code içinde, proje kökünde)
/dev-team "görev ekleme, listeleme, tamamlama ve silme özellikleri olan bir REST API'si"

# 3) (Coder ilk kodu ürettikten sonra) API'yi canlı görmek için
docker compose up devteam
# → http://localhost:8000/docs (Swagger UI)

# 4) Testleri elle tekrar çalıştırmak isterseniz
docker compose run --rm devteam pytest -v
docker compose run --rm devteam ruff check .
```

`/dev-team` argümansız çağrılırsa, `state/state.json`'daki `mevcut_asama`'ya bakıp kaldığı yerden devam eder (yarıda kesilen bir koşuyu sürdürmek için).

## Dizin haritası

| Yol | İçerik |
|---|---|
| `.claude/agents/*.md` | Beş uzman ajan tanımı |
| `.claude/commands/dev-team.md` | Koordinatör — dinamik yönlendirme mantığı |
| `state/state.json` | Aktif çalışmanın durumu (blackboard) |
| `state/reports/tur-N-*.json` | Her turun QA/Reviewer ham yapılandırılmış çıktısı |
| `state/archive/` | Tamamlanan koşuların donmuş kopyası |
| `state/eskalasyon-paketi.md` | Yalnızca eskalasyon tetiklenirse oluşur |
| `docs/requirements.md`, `docs/architecture.md` | PO ve Mimar çıktıları |
| `workspace/task-manager-api/` | Coder'ın ürettiği gerçek ürün (FastAPI + pytest) |
| `docker/`, `docker-compose.yml` | Tüm Python çalışma zamanı burada izole |
| `SKILL.md` | Myskillos paket tanımı |
| `sunum/dev-team-sunum.pdf` | Sunum dosyası (8 sayfa, geniş ekran) |

> Not: `ders-materyalleri/` klasörü (haftalık ders notu PDF'leri + özet) bu projenin kapsamı dışındadır, `.gitignore`'da hariç tutulmuştur ve teslim edilecek pakete dahil DEĞİLDİR — sadece kişisel referans için yerelde tutulmaktadır.

## Ders kavramlarıyla eşleme

| Bileşen | Dersteki karşılığı |
|---|---|
| `state/state.json` | Hafta 2 — devir sözleşmesi / bağlam izolasyonu; Hafta 11 — özet tutma, ham log tutmama |
| QA/Reviewer JSON şemaları | Hafta 10 — yapılandırılmış hata yanıtı (`retriable`, `oneri`) |
| Max tur + tekrarlanan hata kontrolü | Hafta 10 — sınırlı self-correction döngüsü |
| Eskalasyon paketi | Hafta 12 — yapılandırılmış eskalasyon (ne denendi/neden takıldı/ne gerekiyor) |
| Koordinatörün "kılavuz, sabit kod değil" yönlendirmesi | Hafta 1 & 3 — kontrol akışını modelin belirlemesi, Routing |
| En az yetki (QA `app/`'a dokunamaz, Reviewer hiçbir şey çalıştırmaz) | Hafta 4 & 7 — araç tasarımında en az yetki |
| Docker izolasyonu | Hafta 9 — sunucu/çalışma zamanının "kapı görevlisi" gibi izole edilmesi |

## Çalıştığının kanıtı — gerçek koşu sonuçları (2026-08-18)

**Tur 1 — organik ilk üretim:** PO → Mimar → Coder tam otonom çalıştı. QA: **63/63 test PASSED, ruff 0 hata**, güvenlik kontrol listesi temiz → `gecti: true`. Reviewer: **onaylandı** (`guven: yüksek`). İlk denemede hiç red çıkmadı — commit `d98a7d3`.

**Senaryo B — kasıtlı regresyon ile geri bildirim döngüsünü kanıtlama:** Tur 1'in organik olarak temiz geçmesi, "reddet → düzelt → tekrar onayla" döngüsünün gerçekten çalıştığını göstermedi. Bunu şeffafça kanıtlamak için `complete_task` endpoint'indeki 404 kontrolü bilinçli olarak kaldırıldı (commit `42810d0`, commit mesajında açıkça "DEMO: kasıtlı regresyon" diye işaretli):

1. **Tur 2 — QA** kodu önyargısız test etti, regresyonu **kendi başına** yakaladı: 63 testten **16'sı FAILED**, kök nedeni doğru teşhis etti (`state/reports/tur-2-qa.json`).
2. **Tur 2 — Reviewer** QA'nın bulgusuna kör güvenmedi, `git diff` ile bağımsız doğruladı, **reddetti** (`kaynak: kod, şiddet: blocker, güven: yüksek` — `state/reports/tur-2-review.json`).
3. **Coder (düzeltme modu)** SADECE bildirilen bulguyu düzeltti, kaldırılan 404 kontrolünü geri ekledi — kapsam sürüklenmedi.
4. **Tur 3 — QA** bağımsız olarak yeniden test etti: **63/63 PASSED, 0 lint hatası** (`state/reports/tur-3-qa.json`).
5. **Tur 3 — Reviewer** nihai onayı verdi (`state/reports/tur-3-review.json`) — commit `1a92be8`.

Tüm ham yapılandırılmış raporlar `state/reports/` altında, tam kronoloji `state/archive/task-manager-api_2026-08-18.json` içinde, git geçmişi `git log --oneline` ile görülebilir. Ayrıca canlı API elle doğrulandı: `docker compose up -d devteam` → `GET /docs` → 200, `POST /tasks` → görev oluşturuldu, `GET /tasks` → listelendi.

## Bilinen sınırlamalar

- Depolama in-memory'dir (kalıcı DB yok) — kapsam bilinçli olarak orkestrasyona odaklanmak için daraltıldı.
- QA'nın "`app/`'a dokunmama" kuralı araç-izni düzeyinde değil, **süreç/prompt disipliniyle** zorlanıyor; Code Reviewer bunu her turda `git diff` ile fiilen denetliyor (bkz. Hafta 12 — güven kalibrasyonu, mutlak teknik garanti yoksa denetim katmanı eklenir).
- `.myskillos/skill.json` yerine gerçek platform formatı olan kök `SKILL.md` kullanıldı — bkz. `.myskillos/NOTE.md`.
