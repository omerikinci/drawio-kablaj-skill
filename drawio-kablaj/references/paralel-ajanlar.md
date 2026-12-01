# Paralel ajan brifingi (şablon)

Her ajana 1–2 parça ver. Ajanın geçmişi yoktur, brifing tek bağlamıdır. `{…}` alanlarını doldur. Her ajanın **ayrı** bir scratch klasörü (`{tmp}/kablaj-{ajan}`, `{tmp}` geçici dizin) ve **ayrı** bir CDP portu olmalı (19231, 19232, …).

```text
You are adding parts to a draw.io wiring-diagram ("kablaj") part library. Other agents work in
parallel in the same folder: write ONLY the files listed as yours. Do NOT run git write commands.

## Your parts
- slug `{ad}`: {parçanın ne olduğu, ne doğrulanmalı}. Product page: {url}

## Read first
- Skill: {skill}/SKILL.md and {skill}/references/*.md (module format, port rules, verification).
- Quality reference: {skill}/ornekler/parcalar/*.py and {skill}/ornekler/onizleme/*.png.
- Project: {proje} (kablaj.json, parcalar/).

## Produce
{proje}/parcalar/{ad}.py defining PARCA. Scratch: {tmp}/kablaj-{ajan}/. All visible text in {dil}.
Views: the physically meaningful ones (≥ 2) + last `Bağlantı sembolü` (stub()).

## Accuracy (most important)
1. Pinout: names/numbers exactly as the datasheet; state the viewing direction of every view; mirror
   left↔right between front and rear/bottom views; mark pin 1; write the pinout source in `note`.
2. Dimensions to scale (one px/mm). If the shop page has no drawing or you are unsure, search
   alternative sources (manufacturer PDF, LCSC, Mouser, DigiKey, TME, equivalent parts, photos),
   cross-check two, and record which you used in `note`.
3. Never invent silently: anything guessed or representative goes into `note`.

## Ports (caused real bugs before)
Every terminal is a port() OUTSIDE the body, linked with lead(); same side → same axis, ≥ 20 px apart;
fan out dense pitches keeping order; labels never overlap ports/leads.

## Test loop (until clean)
python3 {skill}/scripts/derle.py {proje} --sadece {ad} --cikis {tmp}/kablaj-{ajan}/out
python3 {skill}/scripts/onizle.py {tmp}/kablaj-{ajan}/out/{katalog} {tmp}/kablaj-{ajan}/png   # LOOK at it
{py} {skill}/scripts/qa.py {tmp}/kablaj-{ajan}/out/{kutuphane} --baslat --port {port}  # must end "hata 0"
Do not run exports while qa.py runs.

## Final report
Per part: what it is, views + viewing direction, terminal order/positions, px/mm, dimensions with
source URLs, pinout source, guesses, qa.py result line, PNG paths.
```

## Ajan bitince
1. PNG'yi kendin incele. Pin sırasını, aynalamayı, üst üste binmeyi ve ölçeği kontrol et.
2. Pinout'un riskli olduğu parçalarda (USB, IDC, çok pinli konnektörler) üretici çizimini kendin aç ve karşılaştır.
3. Bütün projeyi derle. Sonra bütün kütüphane üzerinde `kontrol.py` ve `qa.py` çalıştır.
4. Parça adı olarak mağaza stok kodu kullanılmışsa düzelt ya da açıkça "mağaza kodu" diye belirt.
