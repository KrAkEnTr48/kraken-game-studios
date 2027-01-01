# Kraken Game Studios

[Stüdyoyu keşfet](https://kraken-game-studios.cottonbarn513.chatgpt.site/?lang=tr) · [Ücretsiz indir](https://kraken-game-studios.cottonbarn513.chatgpt.site/kraken-game-studios.zip) · [Demoyu oyna](https://kraken-game-studios.cottonbarn513.chatgpt.site/demo.html?lang=tr) · [English](README.md)

**ChatGPT ve Codex için açık kaynak oyun geliştirme aracı.** Oyuncunun ne yapmasını istediğini anlat. Stüdyo işi paylaştırabilir, özgün modeller üretebilir, oynanışı kodlayabilir ve sonucu test edebilir. 2.0.0 sürümünde 10 departman, 60 uzmanlık rolü ve 8 Python aracı var.

[![Blender’da üretilen devriye teknesi ve keşif dronu](docs/media/harbor.jpg)](https://kraken-game-studios.cottonbarn513.chatgpt.site/?lang=tr#workshop)

## İlk görevini ver

> $kraken-game-studios Telefonda ve klavyeyle oynanabilen küçük bir liman savunma oyunu hazırla. Kapının enerjiye ihtiyacı olsun. Oyuncu kapıyı savunmakla batarya toplamak için uzaklaşmak arasında seçim yapsın. Çalışan bir prototip teslim et. Kazanma, kaybetme ve yeniden başlatma akışlarını test et.

Modelleme örneğini [3B atölyede](https://kraken-game-studios.cottonbarn513.chatgpt.site/?lang=tr#workshop) inceleyebilirsin. Tidal sandığı için planlayıcı, sanat yönetmeni, nesne modelleme sanatçısı ve denetçi birlikte çalıştı. Menteşeyi dene veya [1.472 üçgenli GLB dosyasını](docs/Tidal.glb) indir.

## Kurulum

**ChatGPT.** Hesabında içe aktarma açıksa [kraken-game-studios.zip](https://kraken-game-studios.cottonbarn513.chatgpt.site/kraken-game-studios.zip) dosyasını indir ve arşivi açmadan **Plugins → Skills → Add → Upload from your computer** yolunu izle. İçeriği kontrol edip kurulumu tamamla. Yeni bir sohbette Kraken Game Studios’u seç ve ilk görevi dene. Kurulum için içinde tek bir klasör ve onun altında `SKILL.md` bulunan paketi kullan.

**Codex.** Kurulum arşivini `~/.agents/skills/` veya projenin `.agents/skills/` dizinine aç. Bu dizinin hemen altında `kraken-game-studios/SKILL.md` olmalı. Yeni bir oturum aç ve `$kraken-game-studios` seçeneğini kullan.

**[Vercel Skills](https://github.com/vercel-labs/skills) ile kurulum.** Codex projenin kökünde şu komutu çalıştır ve önerilen kurulumu kontrol et.

```sh
npx skills add KrAkEnTr48/kraken-game-studios --skill kraken-game-studios -a codex
```

**Kaynak koddan kurulum.** Kaynak arşivinin kökünde Python 3.9 veya üstüyle aşağıdaki komutları çalıştır. Windows’ta `python3` yerine `py` kullanabilirsin.

```sh
python3 install.py --check
python3 install.py
```

İlk komut hedefi gösterir. İkincisi dosyaları yerel olarak kopyalar ve mevcut kurulumun üzerine yazmaz. Hedefi değiştirmek için iki komuta da `--skills-dir DİZİN` ekle. Yalnızca komut satırı araçlarını kullanacaksan kurulumu atlayabilirsin.

## Stüdyoda neler var?

| Hedef | Başlangıç noktası | Kontrol edebileceklerin |
| --- | --- | --- |
| Görevleri paylaştır | [Görev dağılımı](skills/kraken-game-studios/references/dispatch.md) | Sorumlular, bağımlılıklar ve kabul ölçütleri |
| Dövüş hissini iyileştir | [Oynanış](skills/kraken-game-studios/references/feel.md) | Zamanlama, hasar ve kare süreleri |
| 3B nesne üret | [Modelleme](skills/kraken-game-studios/references/models.md) | Geometri, dönüş merkezleri ve animasyonlar |
| Sürümü hazırla | [Yayın kontrolleri](skills/kraken-game-studios/references/release.md) | Test kanıtları, doğrulanamayan konular ve engeller |

Aynı anda çalışabilecek ajan sayısını kullandığın ortam belirler. Tek ajanlı ortamlarda asistan seçtiğin rolleri sırayla üstlenebilir. Görev takip aracı kayıt tutar. Ajanları çalıştığın platform başlatır. Model üretimi için glTF destekli Blender, motor içi testler için ilgili editör ve proje erişimi gerekir.

## Yerel deneme

Kaynak kodun kökünde sanat ekibini listele, aynı başlangıç değeriyle tekrarlanabilen dalgalar oluştur ve örnek modelin üçgen sayısını kontrol et.

```sh
python3 skills/kraken-game-studios/scripts/studio.py catalog --profile art
python3 skills/kraken-game-studios/scripts/waves.py --seed 22 --players 5 --waves 4
python3 skills/kraken-game-studios/scripts/inspect_glb.py docs/Tidal.glb --max-triangles 1500
```

[Tüm araçların kılavuzu](skills/kraken-game-studios/SKILL.md) İngilizcedir. Çevrimdışı oyun için `docs/demo.html` dosyasını aç. Sitenin tamamı için `python3 -m http.server 8000 --bind 127.0.0.1 --directory docs` komutunu çalıştır ve [yerel sayfayı](http://127.0.0.1:8000/?lang=tr) aç.

## Katkıda bulun

Özgün örnekler kullan. Davranış değişikliklerine tekrarlanabilir bir test ekle. Skill dosyalarını düzenlediğinde `python3 build.py` ile arşivi, [sağlama toplamını](docs/SHA256SUMS.txt), rol listesini ve demoyu yeniden üret. Değişiklikleri göndermeden önce `python3 -m unittest discover -s tests -v` çalıştır. Denediğin motorları ve cihazları belirt.

## Lisans

[MIT](LICENSE) © 2027 Kraken Studios. Lisans bildirimini koruyarak araçları kullanabilir, değiştirebilir ve dağıtabilirsin. Paket ücretsizdir. Harici ürünlerin ve yapay zekâ hizmetlerinin kendi koşulları ve ücretleri olabilir. Kraken Studios’un bağımsız bir projesidir. OpenAI ile kurumsal bağlantısı yoktur.
