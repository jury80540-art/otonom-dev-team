# Otonom Dev Team — Proje Anayasası

YZL 456 (Ajan Orkestrasyonu ve Multimodal Sistemler) bitirme projesi. Doğal dilde verilen bir REST API isteğini, beş uzman ajanın (Product Owner, Sistem Mimarı, Coder, QA/Tester, Code Reviewer) dinamik olarak yönlendirdiği bir döngüyle, testlerden geçmiş ve gözden geçirilmiş çalışan koda dönüştürür.

## Mutlak Kural: Her Şey Docker İçinde

Bu makinede (Windows) Python, pip, pytest, ruff **kurulu değildir ve kurulmayacaktır**. Tüm Python/test/lint komutları `docker compose run --rm devteam <komut>` üzerinden, konteyner içinde çalıştırılır. Hiçbir ajan `python`, `pip`, `pytest`, `ruff` komutlarını doğrudan host üzerinde çalıştırmamalı — her zaman `docker compose ...` öneki kullanılmalı.

## Mimari — Tek Cümlede

Bir koordinatör komutu (`/dev-team`), beş alt ajanı sırayla `Task` aracıyla çağırır; ajanlar birbiriyle doğrudan konuşmaz, tamamı `state/state.json` adlı **paylaşılan durum dosyası (blackboard)** üzerinden haberleşir — bu, Myskillos platformunun kendi koordinasyon modeliyle birebir örtüşüyor.

## Dizin Haritası

- `.claude/agents/*.md` — beş uzman ajan tanımı
- `.claude/commands/dev-team.md` — koordinatör (dinamik yönlendirme mantığı burada)
- `state/state.json` — aktif çalışmanın durumu (blackboard); `state/reports/` — QA ve Reviewer'ın yapılandırılmış turlar bazlı çıktıları; `state/archive/` — tamamlanan koşuların donmuş kopyası
- `docs/requirements.md`, `docs/architecture.md` — PO ve Mimar'ın çıktıları
- `workspace/task-manager-api/` — Coder'ın ürettiği GERÇEK ürün (FastAPI + pytest)
- `docker/Dockerfile`, `docker-compose.yml` — tüm Python çalışma zamanı burada izole edilir

## Tasarım İlkeleri (dersten)

- **En az yetki**: her ajana sadece görevi için gereken araçlar verilir (örn. QA `app/` dizinini asla değiştiremez, sadece `tests/` altına ekleme yapabilir — Code Reviewer bunu her turda `git diff` ile denetler).
- **Yapılandırılmış hata/karar**: QA ve Reviewer çıktıları her zaman JSON şemasına uyar (`gecti`/`karar`, `bulgular[]`, `retriable`, `oneri`) — asla serbest metin "olmadı" değil.
- **Dinamik yönlendirme**: koordinatör bir sonraki adımı sabit if/else ile değil, Reviewer'ın çıktısını okuyup gerekçe yazarak kendi kararıyla seçer.
- **Sınırlı döngü + eskalasyon**: `max_tur` dolarsa veya aynı hata tekrarlanırsa insana devredilir (`state/eskalasyon-paketi.md`).
- **Blackboard, ham log değil**: `state/state.json` içindeki `gecmis[]` her zaman 1-3 cümlelik özettir; ham düşünce zincirleri asla oraya yazılmaz.
