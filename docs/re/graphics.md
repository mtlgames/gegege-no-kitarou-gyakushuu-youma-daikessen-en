# Japanese drawn as graphics

Source: a sweep of every image section in `DATA.FAD` (138 sections, 125 distinct), read by eye at 1.5x.
Reproduce: `tools/fad.py extract work/fad`, `tools/gfx_sweep.py work/sweep`, `tools/gfx_sheets.py work/sweep work/sw_`.
Images are raw (no compression): `u16 x, y, w, h` + pixels, so a redraw is an in-place write of the same size.
Id = archive entry _ section number. Sizes are in VRAM halfwords. Ruling: translate all of it (D5, D9).
Redraws: `tools/gfx.py` (called by `build.py`; kit `tools/gfxlib.py`, reader `tools/sprites.py`).
`python -X utf8 tools/gfx.py check` proves that every row below is redrawn; `gfx.py sheet OUT [NAME ..]` writes
before/after sheets.

| Image | VRAM | bpp | Text | English |
|---|---|---|---|---|
| 000_1 | 832,0 128x256 | 4 | HUD helper tiles 壁 反 砂 泣 ね 猫 火; ひとやすみじゃ! (pause); boss names カミナリ たんたん坊 ガシャドクロ 輪入道 かまいたち 雪男雪女 白山坊 モウリョウ 大ムカデ 二口女 夜行さん ラグレシア フランケンシュタイン 吸血鬼ドラキュラ バックベアード | EN: tiles Nuri, Ittan, Suna, Kona, Nezu, Neko, Tsuru (火 is つるべ火, the lamp of the Underground Cave); "Break time!"; boss names of the glossary |
| 023_0 | 768,256 192x256 | 4 | Seal: 水木しげる生誕80周年記念作品 | EN: "Celebrating Shigeru Mizuki's 80th Birthday" |
| 024_0 | 384,256 640x256 | 8 | Colour title logo ゲゲゲの鬼太郎 逆襲!妖魔大血戦, split over two pieces | EN: "GeGeGe no Kitaro / Counterattack! / The Great Yokai Battle" |
| 024_1 | 576,0 320x256 | 4 | White logo with furigana; スタートボタンをおすのじゃ; menu: サウンド ステレオ モノラル 振動 オン オフ ゲーム難易度 かんたん ふつう むつかしい つづきから はじめから ずかん せってい 決定; ©水木プロ line | EN: same logo; "Press the START button!"; Sound Stereo Mono Rumble On Off Difficulty Easy Normal Hard Continue New Game Encyclopedia Options OK; Mizuki Pro |
| 055_1 | 832,256 192x256 | 4 | Castle banner 妖怪城, 3 frames | EN: "Yokai Castle" |
| 068_0 | 640,0 192x256 | 8 | House background with the label 鬼太郎の家 painted in | EN: the painted label is cleared, "Kitaro's House" is drawn from 068_1 |
| 068_1 | 384,256 320x256 | 4 | Helper plaques 子泣き爺 猫娘 一反木綿 ぬりかべ ねずみ男 砂かけ婆; letter senders 小坊主 からの手紙 山岳チーム 木こり 屋敷の主人 炭坑夫 村の子供たち 猟師 少女 村人; きろく なかま でかける ポスト; save orbs 一 二 三; 遊戯時間; places 鬼太郎の家 空中妖怪城 鬼泣き墓場 ゲゲゲの森 幽霊屋敷 氷の洞窟 ダイヤモンドの洞窟 涙草原 地底洞窟 百足村 妖界墓場 妖怪城 万年雪山 樹怪 雷岩山 | EN: helper names; "Letter from" + a Young Monk, the Mountaineers, a Woodcutter, the Mansion's Owner, a Coal Miner, the Village Children, a Hunter, a Girl, a Villager; Mailbox, Go Out, Save, Friends; orbs 1 2 3; Play Time; places of the glossary |
| 069_0 | 512,256 256x256 | 8 | Prologue control help (4bpp, right column): ボタンを押すと 妖力がたまります はなすと、 が使えます L1ボタンか R1 L2ボタンか R2 ボタンを押しながら 体内放電 リモコン下駄 指鉄砲 チャンチャンコ | EN: "Press / Hold this button ..." in the dialogue font |
| 077_0 | 576,0 192x256 | 4 | Encyclopedia: 妖怪図鑑 plate (its background's handwriting is decoration); big names 一反木綿 砂かけ婆 ぬりかべ 目玉の親父 子泣き爺 ねずみ男 鬼太郎 と仲間たち 猫娘; buttons with the same 8 names | EN: "Yokai Encyclopedia", names of the glossary, "Kitaro & Friends" |
| 078_0 | 704,256 192x256 | 8 | Kitarou's part labels: 妖気計算装置 目玉の親父のベッド 肺 発電袋 金しばり装置 妖怪へび エネルギー袋 | EN: labels of the glossary |
| 079_0 | 704,256 192x256 | 8 | Medama-Oyaji: 脳みそ 地獄テレビ 目 耳電話 コンピュータ ハート形心臓 手 つめ | EN: labels of the glossary |
| 080_0 | 704,256 192x256 | 8 | Sunakake: 砂まき機関銃 砂まき管 砂管 腸 | EN: labels of the glossary |
| 081_0 | 704,256 192x256 | 8 | Konaki: 鉄の頭 真空脳 重量変化液 みの 皮膚 | EN: labels of the glossary |
| 082_0 | 704,256 192x256 | 8 | Nurikabe: 目 霧発生装置 貯水袋 骨格 蒸気だめ 蒸気噴出口 | EN: labels of the glossary |
| 083_0 | 704,256 192x256 | 8 | Ittan-Momen: 骨質尖端 目 空気調整機能 繊維膜 体 | EN: labels of the glossary |
| 084_0 | 704,256 192x256 | 8 | Neko-Musume: 猫目 胃 変身機能 | EN: labels of the glossary |
| 085_0 | 704,256 192x256 | 8 | Nezumi-Otoko: 夢見る機能 好奇心機能 口臭袋 舌 歯 心臓 胃 皮膚病 | EN: labels of the glossary |
| 097_0 | 448,256 192x256 | 8 | Copyright card 原作 水木しげる「ゲゲゲの鬼太郎」 製作・制作 コナミ株式会社 / 株式会社コナミコンピュータエンタテインメントジャパン; 終; credit 協力 株式会社水木プロダクション | EN: Original Work, Developed by, Produced by, The End, In Cooperation with Mizuki Productions |
| 097_1 | 640,0 128x256 | 4 | さいごまで遊んでくれてありがとう!; 匹 回; ゲーム難易度 力尽きた回数 妖怪退治数 遊戯時間 かんたん ふつう むつかしい; stamps たいへんよくできました よくできました がんばりましょう | EN: "Thanks for playing to the end!"; Difficulty, Times Defeated, Yokai Beaten, Play Time; Easy Normal Hard; stamps Superb work! Well done! Keep trying! |
| 098_0 | 640,256 128x256 | 8 | Credits, painted on the picture: 声の出演 | EN: Voice Cast |
| 099_0 | 512,256 128x256 | 8 | 鬼太郎 松本梨香 / 目玉の親父 熊倉一雄 | EN: Kitaro Rica Matsumoto, Medama-Oyaji Kazuo Kumakura |
| 100_0 | 640,256 128x256 | 8 | ねずみ男 野沢那智 / 砂かけ婆 堀絢子 / 子泣き爺 穂積隆信 | EN: Nezumi-Otoko Nachi Nozawa, Sunakake-Babaa Junko Hori, Konaki-Jijii Takanobu Hozumi |
| 101_0 | 512,256 128x256 | 8 | 一反木綿 緒方賢一 / ぬりかべ 富田耕生 / 猫娘 宮村優子 | EN: Ittan-Momen Kenichi Ogata, Nurikabe Kosei Tomita, Neko-Musume Yuko Miyamura |
| 102_0 | 640,256 128x256 | 8 | 石井康嗣 大塚明夫 大竹宏 金子はりい 飯塚昭三 | EN: Shozo Iizuka, Koji Ishii, Akio Otsuka, Hiroshi Otake, Harii Kaneko |
| 103_0 | 512,256 128x256 | 8 | 高島雅羅 竹内順子 種子 内藤玲 小林清志 | EN: Kiyoshi Kobayashi, Gara Takashima, Junko Takeuchi, Taneko, Ryo Naito |
| 104_0 | 640,256 128x256 | 8 | 蓮岳大 広瀬正志 前田剛 森訓久 西松和彦 (五十音順) | EN: Kazuhiko Nishimatsu, Takehiro Hasu, Masashi Hirose, Takeshi Maeda, Kunihisa Mori, (in Japanese alphabetical order) |
| 105_0 | 512,256 128x256 | 8 | スタッフ | EN: Staff |
| 106_0 | 640,256 128x256 | 8 | エグゼクティブプロデューサー 吉岡基行 下村聡 | EN: Executive Producers, Motoyuki Yoshioka, Satoshi Shimomura |
| 107_0 | 512,256 128x256 | 8 | プロデューサー 下道隆 | EN: Producer, Takashi Shimomichi |
| 108_0 | 640,256 128x256 | 8 | ディレクター 内田和伸 田中寿知 | EN: Directors, Kazunobu Uchida, Hisatomo Tanaka |
| 109_0 | 512,256 128x256 | 8 | 制作協力 株式会社アスペクト | EN: Production Assistance, Aspect Corporation |
| 110_0 | 640,256 128x256 | 8 | ゲーム企画 山本和哉 | EN: Game Planning, Kazuya Yamamoto |
| 111_0 | 512,256 128x256 | 8 | サウンドデザイン 松島加代子 | EN: Sound Design, Kayoko Matsushima |
| 112_0 | 640,256 128x256 | 8 | グラフィック監修 中村圭彦 | EN: Graphics Supervisor, Yoshihiko Nakamura |
| 113_0 | 512,256 128x256 | 8 | 背景デザイン 佐縁馬真? / システムデザイン 増沢隆寛 | EN: Background Design, Makoto Saenma, System Design, Takahiro Masuzawa |
| 114_0 | 640,256 128x256 | 8 | キャラクターデザイン 吉長輝昭 若林守 | EN: Character Design, Teruaki Yoshinaga, Mamoru Wakabayashi |
| 115_0 | 512,256 128x256 | 8 | メインプログラム 岡本利昭 / サブプログラム 木下真憲 | EN: Main Program, Toshiaki Okamoto, Sub Program, Masanori Kinoshita |
| 116_0 | 640,256 128x256 | 8 | パッケージイラスト原画 水木しげる | EN: Original Package Illustration, Shigeru Mizuki |
| 117_0 | 512,256 128x256 | 8 | キャスティングコーディネート 木田昌美 株式会社ネルケプランニング / 音声収録 古澤利久 | EN: Casting Coordinator, Masami Kida, Nelke Planning Co., Ltd., Voice Recording, Toshihisa Furusawa |
| 118_0 | 640,256 128x256 | 8 | プロダクトデザイン 杉山真由 / HP制作 石井悠子 高橋宏明 / デバッグ 株式会社ドリームス | EN: Product Design, Mayu Sugiyama, Website, Yuko Ishii, Hiroaki Takahashi, Debugging, Dreams Co., Ltd. |
| 119_0 | 512,256 128x256 | 8 | プロモーション 吉田敦 横島恵美子 | EN: Promotion, Atsushi Yoshida, Emiko Yokoshima |
| 120_0 | 640,256 128x256 | 8 | スペシャルサンクス コナミ株式会社 北上一三 皆川綾子 株式会社コナミコンピュータエンタテインメントジャパン 杉本則之 | EN: Special Thanks, Konami Corporation, Kazumi Kitaue, Ayako Minagawa, Konami Computer Entertainment Japan, Noriyuki Sugimoto |
| 121_0 | 512,256 128x256 | 8 | 株式会社アスペクト 及川和行 佐藤幸夫 三草康二郎 中園秀之 | EN: Aspect Corporation, Kazuyuki Oikawa, Yukio Sato, Kojiro Mikusa, Hideyuki Nakazono |
| 122_0 | 640,256 128x256 | 8 | カラーン コローン (the sound of his wooden sandals, lettered down the grass of the last picture, and the yellow ゲ marks of his theme song on the path; found by a playtester and the visual QA) | EN: Clip clop, Ge |

## Sprite records (verified: `sprites.py` draws every group like the game; English cells moved this way show right)
- Section type 5 = u32 offsets of groups; group = u32 offsets of frames; every offset counts from the section start.
- Frame = 16-byte records `<6H2h>`: tpage, clut, u, v, w, h, x, y; ended by u16 0xFFFF. The first record is in front.
- tpage: bits 0-3 = VRAM x / 64, bit 4 = y 256, bits 7-8 = depth. clut = y << 6 | x / 16.
- Some groups are drawn with 256 colours although their records say 16: `sprites.DEEP`.
- Palettes: section type 0x80010000, loaded at VRAM (0,480), 512 bytes a row. Screen position = x + 128, y + 128.
- Status bar (boss names, helper tiles, pause): entry 3 section 0 (type 0xD), records 0xA050-0xA7E0, page 0xD.
  u 56-255, v 216-255 of that page is blank and the game never writes it (VRAM of all 38 scene states):
  "Vampire Dracula" sits at u56 v216, 106x19.
- Results screen (image 097_1): group 2 of entries 123-128, the same in all six.
- Credits 098-121: 8 bpp pictures. Even entries load at 640,256 and are cut like entry 97 group 3 frame 0 (page 0x1A);
  odd ones at 512,256, like group 2 frame 0 (page 0x18).
- The seal (023_0) is group 2 frame 0, 4 bpp, page 0x1E.

## Notes
- The credit pairs (098/099, 100/101 ...) share one background: text is removed from one with the pixels of the other.
- Shop signs inside the credit pictures (大売出し, さとちゃん食堂, ナカムラ美容院) and gravestone or talisman writing in
  stage art are scenery and stay (D9). KONAMI logos (023_0) are already Latin.
- 序章 and the other stage titles come from the text sections, not from graphics.
- Encyclopedia buttons (077-085): the cursor's two flames stand on both ends of the chosen board, so the lettering keeps to
  x 20-86 of a friend's board (104 px) and 18-106 of a part's (128 px); measured over 14 frames of the flicker. The original's short names never reached them.
- Every row above was seen in the running game (phase 8); `tools/phase8.py` maps each to its tour scene. The game has no
  game-over screen.
