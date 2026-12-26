# Japanese drawn as graphics

Source: a sweep of every image section in `DATA.FAD` (138 sections, 125 distinct), read by eye at 1.5x.
Reproduce: `tools/fad.py extract work/fad`, `tools/gfx_sweep.py work/sweep`, `tools/gfx_sheets.py work/sweep work/sw_`.
Images are raw (no compression): `u16 x, y, w, h` + pixels, so a redraw is an in-place write of the same size.
Id = archive entry _ section number. Sizes are in VRAM halfwords. All are drawn as sprites or background cells from
VRAM (guess; the sprite rectangles are not traced yet: a wider English label needs its rectangle table).
Ruling: translate all of it. Seen = reached in the recon tour.

| Image | VRAM | bpp | Text | Seen |
|---|---|---|---|---|
| 000_1 | 832,0 128x256 | 4 | HUD helper tiles 壁 反 砂 泣 ね 猫 火; ひとやすみじゃ! (pause); boss names カミナリ たんたん坊 ガシャドクロ 輪入道 かまいたち 雪男雪女 白山坊 モウリョウ 大ムカデ 二口女 夜行さん ラグレシア フランケンシュタイン 吸血鬼ドラキュラ バックベアード | boss name bar |
| 023_0 | 768,256 192x256 | 8 | Seal: 水木しげる生誕80周年記念作品 | yes |
| 024_0 | 384,256 640x256 | 8 | Colour title logo ゲゲゲの鬼太郎 逆襲!妖魔大血戦, split over two pieces | yes |
| 024_1 | 576,0 320x256 | 4 | White logo with furigana; スタートボタンをおすのじゃ; menu: サウンド ステレオ モノラル 振動 オン オフ ゲーム難易度 かんたん ふつう むつかしい つづきから はじめから ずかん せってい 決定; ©水木プロ line | yes |
| 055_1 | 832,256 192x256 | 4 | Castle banner 妖怪城, 3 frames | no |
| 068_0 | 640,0 192x256 | 8 | House background with the label 鬼太郎の家 painted in | no |
| 068_1 | 384,256 320x256 | 4 | Helper plaques 子泣き爺 猫娘 一反木綿 ぬりかべ ねずみ男 砂かけ婆; letter senders 小坊主 からの手紙 山岳チーム 木こり 屋敷の主人 炭坑夫 村の子供たち 猟師 少女 村人; きろく なかま でかける ポスト; save orbs 一 二 三; 遊戯時間; places 鬼太郎の家 空中妖怪城 鬼泣き墓場 ゲゲゲの森 幽霊屋敷 氷の洞窟 ダイヤモンドの洞窟 涙草原 地底洞窟 百足村 妖界墓場 妖怪城 万年雪山 樹怪 雷岩山 | no |
| 069_0 | 512,256 256x256 | 8 | Prologue control help (4bpp, right column): ボタンを押すと 妖力がたまります はなすと、 が使えます L1ボタンか R1 L2ボタンか R2 ボタンを押しながら 体内放電 リモコン下駄 指鉄砲 チャンチャンコ | no |
| 077_0 | 576,0 192x256 | 4 | Encyclopedia: 妖怪図鑑 plate (its background's handwriting is decoration); big names 一反木綿 砂かけ婆 ぬりかべ 目玉の親父 子泣き爺 ねずみ男 鬼太郎 と仲間たち 猫娘; buttons with the same 8 names | no |
| 078_0 | 704,256 192x256 | 8 | Kitarou's part labels: 妖気計算装置 目玉の親父のベッド 肺 発電袋 金しばり装置 妖怪へび エネルギー袋 | no |
| 079_0 | 704,256 192x256 | 8 | Medama-Oyaji: 脳みそ 地獄テレビ 目 耳電話 コンピュータ ハート形心臓 手 つめ | no |
| 080_0 | 704,256 192x256 | 8 | Sunakake: 砂まき機関銃 砂まき管 砂管 腸 | no |
| 081_0 | 704,256 192x256 | 8 | Konaki: 鉄の頭 真空脳 重量変化液 みの 皮膚 | no |
| 082_0 | 704,256 192x256 | 8 | Nurikabe: 目 霧発生装置 貯水袋 骨格 蒸気だめ 蒸気噴出口 | no |
| 083_0 | 704,256 192x256 | 8 | Ittan-Momen: 骨質尖端 目 空気調整機能 繊維膜 体 | no |
| 084_0 | 704,256 192x256 | 8 | Neko-Musume: 猫目 胃 変身機能 | no |
| 085_0 | 704,256 192x256 | 8 | Nezumi-Otoko: 夢見る機能 好奇心機能 口臭袋 舌 歯 心臓 胃 皮膚病 | no |
| 097_0 | 448,256 192x256 | 8 | Copyright card 原作 水木しげる「ゲゲゲの鬼太郎」 製作・制作 コナミ株式会社 / 株式会社コナミコンピュータエンタテインメントジャパン; 終; credit 協力 株式会社水木プロダクション | no |
| 097_1 | 640,0 128x256 | 4 | さいごまで遊んでくれてありがとう!; 匹 回; ゲーム難易度 力尽きた回数 妖怪退治数 遊戯時間 かんたん ふつう むつかしい; stamps たいへんよくできました よくできました がんばりましょう | no |
| 098_0 | 640,256 128x256 | 8 | Credits, painted on the picture: 声の出演 | no |
| 099_0 | 512,256 128x256 | 8 | 鬼太郎 松本梨香 / 目玉の親父 熊倉一雄 | no |
| 100_0 | 640,256 128x256 | 8 | ねずみ男 野沢那智 / 砂かけ婆 堀絢子 / 子泣き爺 穂積隆信 | no |
| 101_0 | 512,256 128x256 | 8 | 一反木綿 緒方賢一 / ぬりかべ 富田耕生 / 猫娘 宮村優子 | no |
| 102_0 | 640,256 128x256 | 8 | 石井康嗣 大塚明夫 大竹宏 金子はりい 飯塚昭三 | no |
| 103_0 | 512,256 128x256 | 8 | 高島雅羅 竹内順子 種子 内藤玲 小林清志 | no |
| 104_0 | 640,256 128x256 | 8 | 蓮岳大 広瀬正志 前田剛 森訓久 西松和彦 (五十音順) | no |
| 105_0 | 512,256 128x256 | 8 | スタッフ | no |
| 106_0 | 640,256 128x256 | 8 | エグゼクティブプロデューサー 吉岡基行 下村聡 | no |
| 107_0 | 512,256 128x256 | 8 | プロデューサー 下道隆 | no |
| 108_0 | 640,256 128x256 | 8 | ディレクター 内田和伸 田中寿知 | no |
| 109_0 | 512,256 128x256 | 8 | 制作協力 株式会社アスペクト | no |
| 110_0 | 640,256 128x256 | 8 | ゲーム企画 山本和哉 | no |
| 111_0 | 512,256 128x256 | 8 | サウンドデザイン 松島加代子 | no |
| 112_0 | 640,256 128x256 | 8 | グラフィック監修 中村圭彦 | no |
| 113_0 | 512,256 128x256 | 8 | 背景デザイン 佐縁馬真? / システムデザイン 増沢隆寛 | no |
| 114_0 | 640,256 128x256 | 8 | キャラクターデザイン 吉長輝昭 若林守 | no |
| 115_0 | 512,256 128x256 | 8 | メインプログラム 岡本利昭 / サブプログラム 木下真憲 | no |
| 116_0 | 640,256 128x256 | 8 | パッケージイラスト原画 水木しげる | no |
| 117_0 | 512,256 128x256 | 8 | キャスティングコーディネート 木田昌美 株式会社ネルケプランニング / 音声収録 古澤利久 | no |
| 118_0 | 640,256 128x256 | 8 | プロダクトデザイン 杉山真由 / HP制作 石井悠子 高橋宏明 / デバッグ 株式会社ドリームス | no |
| 119_0 | 512,256 128x256 | 8 | プロモーション 吉田敦 横島恵美子 | no |
| 120_0 | 640,256 128x256 | 8 | スペシャルサンクス コナミ株式会社 北上一三 皆川綾子 株式会社コナミコンピュータエンタテインメントジャパン 杉本則之 | no |
| 121_0 | 512,256 128x256 | 8 | 株式会社アスペクト 及川和行 佐藤幸大 三草康二郎 中園秀之 | no |

- Credit names were read from greyscale sheets: names with `?`, and every reading of a person's name, need a check at
  full size with the palette before phase 6. The credit pairs (098/099, 100/101...) share one background picture, so
  text can be removed from one by copying clean pixels from the other where they don't overlap.
- Shop signs inside the credit pictures (大売出し, さとちゃん食堂, ナカムラ美容院) and gravestone or talisman
  writing in stage art are scenery, part of the drawing. Default: leave.
- KONAMI logos (023_0) are already Latin.
- Still to confirm in game with the debug tool: game over, stage title cards (序章 comes from text 069.35, not
  graphics), map place labels, and that nothing Japanese appears that is not in this list or in the strings.
