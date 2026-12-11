# Comparative Script-Master Reference Images

This directory records visual exemplars for the four non-running scripts in the 快雪時晴帖 five-script benchmark. These are **style references**, not alternate historical transcriptions of Wang Xizhi's 24-character text.

## Selected masters and sources

| Script | Master | Reference work | Source / rights |
|---|---|---|---|
| 楷書 | 顏真卿 (Yan Zhenqing) | 多宝塔碑 / Duobao Pagoda Stele rubbing | The Metropolitan Museum of Art, object 1977.375.13; Open Access Public Domain image. The Smithsonian separately identifies Yan Zhenqing as the calligrapher of the Duobao Pagoda Stele (F1976.26). |
| 草書 | 懷素 (Huaisu) | 自敘帖 / Autobiography, 777 | Wikimedia Commons reproduction of the National Palace Museum work; CC0 / Public Domain Mark. |
| 隸書 | 何紹基 (He Shaoji) | 隸書橫幅 (1871) | National Palace Museum, object 贈書000260 / work 31713; downloadable image options CC0 (1MP) and CC BY 4.0 (6MP). |
| 篆書 | 鄧石如 (Deng Shiru) | 《荀子》古文篆書軸 (1796) | Wikimedia Commons reproduction of the Palace Museum work; Public Domain Mark. |

## Download status

- [IMPLEMENTED] Source records, source links, rights notes, and a local download helper have been added.
- [NOT YET DOWNLOADED] The image/PDF binaries are **not** committed by this change. The current execution environment could not resolve external image hosts, so the downloads could not be completed or verified here. Run `python download_reference_images.py` from this directory on a machine with internet access.
- The helper stores files under `images/` and verifies that each response is non-empty. Review downloaded file dimensions and attribution before using them in published material.

## Important distinctions

1. These are exemplar images of each master's calligraphy, not versions of 快雪時晴帖.
2. The He Shaoji reference is a separate clerical-script work; its NPM 6MP option requires the stated CC BY 4.0 attribution. The 1MP option is CC0.
3. The Commons files for Huaisu and Deng Shiru are faithful reproductions of public-domain two-dimensional works. The Commons pages explain their rights basis; local law can differ.
4. The Yan Zhenqing image is a rubbing of the Duobao Pagoda Stele, not a manuscript written on paper by Yan himself. It is suitable for script-form study, with that distinction preserved.
5. Do not derive historical stroke sequences, pressure, speed, or brush trajectories from these static images without separate evidence and review.

## Attribution

- Yan Zhenqing image: The Metropolitan Museum of Art, object 1977.375.13, Open Access Public Domain; https://www.metmuseum.org/art/collection/search/64028
- Huaisu image: Wikimedia Commons, *唐懷素自敘帖 卷.png*, CC0; https://commons.wikimedia.org/wiki/File:唐懷素自敘帖_卷.png
- He Shaoji image: 清何紹基隸書橫幅, National Palace Museum, Taipei, CC BY 4.0 (6MP option); attribution: `清何紹基隸書橫幅。國立故宮博物院，台北，CC BY 4.0 @ www.npm.gov.tw`; https://digitalarchive.npm.gov.tw/opendata/Pub/Detail/31713?dep=P&mode=full
- Deng Shiru image: Wikimedia Commons, *Ancient prose from the Xunzi, in seal script.jpg*, Public Domain Mark; https://commons.wikimedia.org/wiki/File:Ancient_prose_from_the_Xunzi,_in_seal_script.jpg
