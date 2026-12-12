# Chinese-mythology zodiac set: public-domain art catalog

- `images/`: 140 JPEGs (about 324 MB), normalised to sRGB at quality 90, long side capped at 5200 px.
- `myth.json`: one record per image, with source, licence and notes.
- `leads.json`: 130 good items that were not downloaded, with URLs and the reason for each.

**Rights rule.** Every downloaded file meets at least one of these conditions:

- the institution marks it CC0 or Public Domain: Met Open Access, AIC `is_public_domain`, Cleveland CC0, the Wellcome Public Domain Mark, Mia `rights_type: Public Domain`, or Rijksmuseum CC0;
- the artist died before 1955 and the work was made before 1931. The latest artists are Kamisaka Sekka (d. 1942, prints 1909–10) and Tsukioka Kōgyo (d. 1927).

**Wikimedia Commons.** Commons images could not be downloaded in this session: `upload.wikimedia.org` answered HTTP 429 to every request. Those picks are in `leads.json` with priority "high (shortlisted pick)", and their file pages and licences have already been checked. Where I could, I fetched the same artwork straight from the holding museum instead (Mia, Rijksmuseum, Met).

## Best pick per figure

| Sign | Figure | # | Best pick | Why |
|---|---|---|---|---|
| Aries | Sun Wukong | 8 | `wukong-yoshitoshi-jade-rabbit` | Yoshitoshi's *Jade Rabbit – Sun Wukong* (1889): Wukong leaping across a huge moon. Iconic, tall format, 3465×4954 scan. Runner-up: `wukong-taito-round-moon` (Wukong blowing his hairs into monkeys inside a silver moon roundel). |
| Taurus | Niulang & Zhinü | 5 | `qixi-rijks-oxherd-weaver-dish` | Famille-rose dish (c.1730–45) with the Weaver at her loom and the Oxherd with his buffalo by the bridge. The only clear image of both lovers that could be downloaded. Better Commons prints (Yoshitoshi's *Moon of the Milky Way*, Chikanobu) are in the leads. |
| Gemini | He-He Erxian | 9 | `hehe-jakuchu-hanshan-shide` | Jakuchū's bold ink silhouette of the two eccentrics with a broom. Very graphic. For a colourful folk image, use `hehe-suzhou-hehe-shen`. |
| Cancer | Chang'e & Jade Rabbit | 11 | `change-yoshitoshi-flight-to-moon` | Yoshitoshi's *Chang E Flees to the Moon* (1885), the definitive Chang'e image. The rabbit prints and Tang moon mirrors support it. |
| Leo | Hou Yi | 2 | `houyi-wellcome-archer-heavenly-dog` | A colourful divine archer aiming into the sky. Strictly it is Zhang Xian shooting the Heavenly Dog, so it is a stand-in. `houyi-wu-shrine-rubbing-fusang-archer` is the archer at the sun tree, but only as a rubbing. **Weak.** |
| Virgo | Guanyin | 14 | `guanyin-kiitsu-sho-kannon` | Suzuki Kiitsu: Kannon in a gold mandorla on lapis blue, about 6000×10000 px original. Runner-up: `guanyin-kyosai-white-robed`. |
| Libra | Nüwa | 3 | `nuwa-qian-huian-album-leaf` | Qian Hui'an (c.1875): Mia describes it as Fuxi and Nüwa at a cauldron of new humans. Gentle; the only Nüwa image actually downloaded. **Weak.** The best Nüwa images (Ming *女媧氏煉石補天*, Tang *伏羲女娲像*) are Commons leads. |
| Scorpio | Zhong Kui | 14 | `zhongkui-kyosai-riding-tiger` | Kyōsai's Zhong Kui on a tiger: dynamic, clean scan. Also strong: `zhongkui-yoshitoshi-dream`, `zhongkui-hokusai-red`. |
| Sagittarius | Erlang Shen | 7 | `erlang-wellcome-third-eye-archer` | Gouache of a three-eyed god with bow, arrows and twin blades. The hound Xiaotian is not shown in any downloaded image. `erlang-met-opera-portrait` (third-eye opera mask, about 1770 px) is the clean alternative. |
| Capricorn | Shoulao | 13 | `shoulao-hokusai-juro-on-deer` | Hokusai's God of Longevity on a deer. For a luxury option, use `shoulao-kano-sansetsu-southern-pole-gold` (gold leaf, 1646). |
| Aquarius | Nezha | 2 | `nezha-wellcome-fire-wheels` | Gouache (c.1850) of Nezha with a spear, standing on fire. A perfect match. `nezha-met-opera-portrait` (with Qiankun ring, about 1750 px) is the second. **Weak** (only 2). |
| Pisces | Dragon King / carp | 15 | `dragon-kogyo-kasuga-ryujin` | Kōgyo's Noh dragon god in a red-gold dragon crown, vivid and full-length. For the carp, use `dragon-gakutei-red-carp-waterfall`. |

## Extras

- **Zhu Bajie** (1): `extra-bajie-gourd-case`.
- **Tang Sanzang** (1): `extra-xuanzang-genjo-portrait`.
- **Jade Emperor / celestial court** (3): `extra-feast-of-peaches-hanging`.
- **Eight Immortals** (5): the `extra-kano-sansetsu-*` gold panels.
- **Dragons** (7): `extra-hiroshige-dragons-among-clouds`, `extra-sesson-dragon-tiger-screens`.
- **Qilin** (2): `extra-cma-immortal-on-qilin*`.
- **Phoenix** (4): `extra-koryusai-phoenix-waves-sun`, `extra-sekka-white-phoenix`.
- **Four Symbols** (5): `extra-han-vermilion-bird-panel`, `extra-met-four-directions-mirror`.
- **Zodiac animals** (3): `extra-suzhou-eight-immortals-zodiac`.
- **Textures** (6): `extra-hokusai-great-wave`, `extra-sekka-rising-waves`, `extra-sekka-small-waves`.

No usable public-domain Pangu or Sha Wujing image was found in the museum APIs. Commons category leads for them were not reviewed.

## Notes

- **Low-contrast sources.** Several items are faint line drawings that need contrast or ink extraction before printing: the Cleveland *Search the Mountain* album leaves (`erlang-cma-*`) and `guanyin-jueji-white-robed`.
- **Cropping.** Text panels on Japanese prints are noted per item in `myth.json`.
- **Smaller files.** These are below 2000 px on the long side: the Met opera-album leaves (about 1750–1770 px) and `erlang-zheng-zhong-searching-mountains` (2000×942).
- **Next steps.** To fill the weak figures, run the "high" entries in `leads.json` once Commons downloads work again. Start with Qixi, Hou Yi and the Wukong Ehon Saiyūki spreads, then Nüwa, Erlang and Nezha.
