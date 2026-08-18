---
name: otonom-dev-team
description: Product Owner, Sistem Mimarı, Coder, QA/Tester ve Code Reviewer ajanlarından oluşan, dinamik yönlendirmeli ve kendi kendini düzelten otonom yazılım geliştirme ekibi. Doğal dilde verilen bir REST API isteğini, testlerden geçmiş ve gözden geçirilmiş çalışan koda dönüştürür.
---

# Otonom Dev Team

YZL 456 (Ajan Orkestrasyonu ve Multimodal Sistemler) bitirme projesi. Beş uzman ajan, bir koordinatör aracılığıyla, paylaşılan bir durum dosyası (blackboard) üzerinden koordine olarak, kullanıcının verdiği bir REST API isteğini uçtan uca inşa eder.

## Nasıl çağrılır

```
/dev-team "görev ekleme, listeleme, tamamlama ve silme özellikleri olan bir REST API'si"
```

## Ajanlar

| Ajan | Dosya | Rol |
|---|---|---|
| Product Owner | `.claude/agents/product-owner.md` | İsteği gereksinime çevirir |
| Sistem Mimarı | `.claude/agents/sistem-mimari.md` | Teknik mimariyi tasarlar |
| Coder | `.claude/agents/coder.md` | Kodu yazar / düzeltir |
| QA/Tester | `.claude/agents/qa-tester.md` | Objektif test + lint + güvenlik taraması |
| Code Reviewer | `.claude/agents/code-reviewer.md` | Onay/red kararı, dinamik yönlendirme girdisi |

Koordinasyon mantığı: `.claude/commands/dev-team.md`.

## Koordinasyon mekanizması

Alt ajanlar birbiriyle doğrudan konuşmaz. Koordinatör, her turdan sonra `state/state.json` (paylaşılan durum / **blackboard**) dosyasını günceller ve bir sonraki ajana yalnızca ihtiyacı olan dilimi geçirir. Bir sonraki adıma karar vermek Reviewer'ın yapılandırılmış çıktısını okuyup gerekçe yazan koordinatörün kendisidir — sabit bir if/else zinciri değildir.

## Çalışma zamanı gereksinimleri

Yalnızca **Docker**. Host makinede Python/pip kurulu olmasına gerek yoktur; tüm çalıştırma/test/lint komutları `docker compose run --rm devteam <komut>` üzerinden konteyner içinde yapılır. Ayrıntı için bkz. `README.md`.

## Not — Myskillos format uyumu

Bu dosya (`SKILL.md`, kök dizinde) ve `.claude/agents/*.md` yapısı, [myskillos.com/learn](https://www.myskillos.com/learn) üzerinde doğrulanan gerçek platform formatına göre hazırlanmıştır (bkz. `.myskillos/NOTE.md`).
