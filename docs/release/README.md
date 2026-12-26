# GeGeGe no Kitaro: Counterattack! The Great Yokai Battle - English translation {VERSION}

Unofficial English fan translation of **ゲゲゲの鬼太郎 逆襲！妖魔大血戦** (GeGeGe no Kitarou: Gyakushuu! Youma Daikessen,
PlayStation, Konami, 2003, SLPM-87286).

This download holds a patch only. You need your own dump of the Japanese disc. Do not share patched discs.

## How to apply

1. Check your dump. It must be exactly this image (one `.bin` with one data track):

   {BASE}

2. Apply the `.xdelta` file to the `.bin` with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher), or:

       xdelta3 -d -B 136686480 -s "GeGeGe no Kitarou - Gyakushuu! Youma Daikessen (Japan).bin" PATCH.xdelta kitarou_en.bin

   (put the patch file's name in place of `PATCH.xdelta`)

3. The result must be:

   {PATCHED}

4. Make a text file `kitarou_en.cue` next to it, with these three lines, and open that file in your emulator:

       FILE "kitarou_en.bin" BINARY
         TRACK 01 MODE2/2352
           INDEX 01 00:00:00

Start from a cold boot. Savestates made on the Japanese disc still hold Japanese text and pictures. Memory card
saves from the Japanese game work.

## What is translated

All dialogue, narration, the encyclopedia, menus, stage and boss names, the title logo, map labels, the results
screen and the credits. Voices and songs are Japanese. Signs and writing that are part of the scenery drawings are
left as drawn.

## Good to know

- Tested in PCSX-Redux with a Japanese BIOS. Not tested on a real console.
- The status bar's helper tiles show short names (Nuri, Ittan, Suna, Kona, Nezu, Neko, Tsuru).
- Faint smudges remain where Japanese was removed from some credit pictures and from the moon on the title screen.
- Some staff names in the credits are the most likely reading of the Japanese, not a confirmed one.

## Credits and licences

Translation made with extensive AI assistance (Claude by Anthropic, reviewed with OpenAI Codex). Not affiliated with
Konami or Mizuki Productions. GeGeGe no Kitarou is (c) Mizuki Productions; the game is (c) 2003 Konami and Konami
Computer Entertainment Japan.

Support: https://ko-fi.com/minhnhattonthat

The patch contains lettering drawn from these fonts, all under the SIL Open Font License 1.1:

- Ark Pixel Font, Copyright (c) 2021, TakWolf (https://takwolf.com).
- Caveat Brush, Copyright 2015 Google Inc. All Rights Reserved.
- PT Sans Narrow, Copyright (c) 2010, ParaType Ltd. (http://www.paratype.com/public), with Reserved Font Names
  "PT Sans" and "ParaType".
- Shojumaru, Copyright (c) 2012 by Brian J. Bonislawsky DBA Astigmatic (AOETI) (astigma@astigmatic.com), with
  Reserved Font Names "Shojumaru".

## SIL Open Font License, Version 1.1 - 26 February 2007

PREAMBLE
The goals of the Open Font License (OFL) are to stimulate worldwide development of collaborative font projects, to
support the font creation efforts of academic and linguistic communities, and to provide a free and open framework in
which fonts may be shared and improved in partnership with others.

The OFL allows the licensed fonts to be used, studied, modified and redistributed freely as long as they are not sold
by themselves. The fonts, including any derivative works, can be bundled, embedded, redistributed and/or sold with any
software provided that any reserved names are not used by derivative works. The fonts and derivatives, however, cannot
be released under any other type of license. The requirement for fonts to remain under this license does not apply to
any document created using the fonts or their derivatives.

DEFINITIONS
"Font Software" refers to the set of files released by the Copyright Holder(s) under this license and clearly marked
as such. This may include source files, build scripts and documentation.

"Reserved Font Name" refers to any names specified as such after the copyright statement(s).

"Original Version" refers to the collection of Font Software components as distributed by the Copyright Holder(s).

"Modified Version" refers to any derivative made by adding to, deleting, or substituting -- in part or in whole -- any
of the components of the Original Version, by changing formats or by porting the Font Software to a new environment.

"Author" refers to any designer, engineer, programmer, technical writer or other person who contributed to the Font
Software.

PERMISSION & CONDITIONS
Permission is hereby granted, free of charge, to any person obtaining a copy of the Font Software, to use, study, copy,
merge, embed, modify, redistribute, and sell modified and unmodified copies of the Font Software, subject to the
following conditions:

1) Neither the Font Software nor any of its individual components, in Original or Modified Versions, may be sold by
itself.

2) Original or Modified Versions of the Font Software may be bundled, redistributed and/or sold with any software,
provided that each copy contains the above copyright notice and this license. These can be included either as
stand-alone text files, human-readable headers or in the appropriate machine-readable metadata fields within text or
binary files as long as those fields can be easily viewed by the user.

3) No Modified Version of the Font Software may use the Reserved Font Name(s) unless explicit written permission is
granted by the corresponding Copyright Holder. This restriction only applies to the primary font name as presented to
the users.

4) The name(s) of the Copyright Holder(s) or the Author(s) of the Font Software shall not be used to promote, endorse
or advertise any Modified Version, except to acknowledge the contribution(s) of the Copyright Holder(s) and the
Author(s) or with their explicit written permission.

5) The Font Software, modified or unmodified, in part or in whole, must be distributed entirely under this license, and
must not be distributed under any other license. The requirement for fonts to remain under this license does not apply
to any document created using the Font Software.

TERMINATION
This license becomes null and void if any of the above conditions are not met.

DISCLAIMER
THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO
ANY WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT OF COPYRIGHT, PATENT,
TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL THE COPYRIGHT HOLDER BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
INCLUDING ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL DAMAGES, WHETHER IN AN ACTION OF CONTRACT, TORT
OR OTHERWISE, ARISING FROM, OUT OF THE USE OR INABILITY TO USE THE FONT SOFTWARE OR FROM OTHER DEALINGS IN THE FONT
SOFTWARE.
