ENTRIES=[]
def E(id, src, series, title, plant, latin, signs, artist, date, medium, line_art, colour, tier, notes="", **kw):
    d=dict(id="herbal-"+id, src=src, series=series, title=title, plant=plant, latin=latin, signs=signs, artist=artist,
           engraver=kw.pop("engraver",""), date=date, medium=medium, line_art=line_art, colour=colour, tier_idea=tier, notes=notes)
    d.update(kw); ENTRIES.append(d)
MET="The Metropolitan Museum of Art"; METL="Public Domain — The Met Open Access (CC0)"
def met(id,obj,img,**kw):
    E(id,f"https://images.metmuseum.org/CRDImages/{img}",institution=MET,licence=METL,page_url=f"https://www.metmuseum.org/art/collection/search/{obj}",**kw)
AICL="CC0 — Art Institute of Chicago (is_public_domain: true)"
def aic(id,obj,imgid,**kw):
    E(id,f"https://www.artic.edu/iiif/2/{imgid}/full/1686,/0/default.jpg",institution="Art Institute of Chicago",licence=AICL,page_url=f"https://www.artic.edu/artworks/{obj}",**kw)

# ---------------- Anna Atkins cyanotypes (Met) ----------------
ATK="Anna Atkins, Photographs of British Algae: Cyanotype Impressions (1843–53)"
for slug,n,obj,lat,tier,note in [
 ("atkins-sargassum","010",291504,"Sargassum bacciferum","UR","branching gulf-weed; white on deep blue"),
 ("atkins-cystoseira-granulata","011",291505,"Cystoseira granulata","SR","dense lacy fan, very graphic"),
 ("atkins-himanthalia","013",291507,"Himanthalia lorea","SR","thongweed: huge looping ribbons with button bases — the most striking abstract plate"),
 ("atkins-laminaria","014",291508,"Laminaria saccharina","UR","single giant kelp blade, very simple silhouette"),
 ("atkins-halydrys","018",291512,"Halydrys siliquosa","SR","sea-oak: crisp branching silhouette, excellent for single-colour/foil"),
 ("atkins-desmarestia-ligulata","019",291513,"Desmarestia ligulata","UR","feathery fronds"),
 ("atkins-desmarestia-aculeata","020",291514,"Desmarestia aculeata","UR","fine line-like branches"),
 ("atkins-chorda","024",291518,"Chorda filum","UR","sea-lace: long hair-like strands on dark indigo"),
 ("atkins-ptilota","034",291528,"Ptilota plumosa","UR","four separate plumose clusters"),
 ("atkins-ceramium","040",291534,"Ceramium rubrum","UR","dense hairy mass"),
 ("atkins-rhodomenia","085",286896,"Rhodomenia polycarpa","SR","bold antler-like fronds"),
]:
    met(slug,obj,f"ph/original/DP-17302-{n}.jpg",series=ATK,title=lat,plant="seaweed (alga)",latin=lat,signs=["pisces"],
        artist="Anna Atkins",date="1843–53",medium="cyanotype",line_art=False,colour=True,tier=tier,
        notes=note+". Photographed as open book page (page edge/spine visible) — crop to the blue sheet. Cyanotype = photogram, high-contrast silhouette; can be converted to a foil mask by thresholding.")
met("atkins-spiraea",285421,"ph/original/DP-510-024.jpg",series="Anna Atkins & Anne Dixon, cyanotypes of flowering plants and ferns (1851–54)",
    title="Spiraea aruncus (Tyrol)",plant="goat's beard",latin="Aruncus dioicus (Spiraea aruncus)",signs=["capricorn"],artist="Anna Atkins (with Anne Dixon)",
    date="1851–54",medium="cyanotype",line_art=False,colour=True,tier="SR",notes="Single loose sheet, leaves + feathery plume, gorgeous. 'Goat's beard' is a natural Capricorn pun.")

# ---------------- Gart der Gesundheit 1485 (Met book 343820, Schöffer) ----------------
GART="Gart der Gesundheit / Hortus Sanitatis (Mainz: Peter Schöffer, 1485)"
for slug,img,title,plant,lat,signs,lin,col,tier,note in [
 ("gart-mandrake-female","DP-12526-004","Mandragora (female mandrake)","mandrake","Mandragora officinarum",["scorpio","capricorn"],True,True,"SR","Hand-coloured woodcut of the mandrake as a naked woman with leaves sprouting from her head — the strangest, most iconic herbal image. Full page with blackletter text; crop to figure."),
 ("gart-bryony","DP-12526-002","Brionia (bryony)","white bryony","Bryonia dioica",["aries","scorpio"],True,False,"MR","Uncoloured outline woodcut, climbing vine with tendrils; clean line art. Culpeper puts bryony under Mars."),
 ("gart-juniper","DP-12526-003","Juniperus (juniper)","juniper","Juniperus communis",["leo"],True,False,"MR","Stiff symmetrical woodcut sprig with berries. Culpeper: juniper is 'a solar shrub' (Sun)."),
 ("gart-virga-pastoris","DP-12526-005","Virga pastoris (wild teasel)","teasel","Dipsacus fullonum",["aries","libra"],True,False,"MR","Spiky thistle-like teasel heads, clean outline woodcut. Culpeper gives teasel to Venus; visually reads as a Mars/Aries thistle."),
 ("gart-vine","DP-12526-006","Vitis (grape vine)","grape vine","Vitis vinifera",["leo","virgo"],True,False,"C","Outline vine with grape cluster; text above. Culpeper: vine 'a most gallant tree of the Sun'."),
]:
    met(slug,343820,f"dp/original/{img}.jpg",series=GART,title=title,plant=plant,latin=lat,signs=signs,artist="Anonymous (designs attributed to Erhard Reuwich); printer Peter Schöffer",
        date="1485",medium="woodcut" if not col else "hand-coloured woodcut",line_art=lin,colour=col,tier=tier,notes=note)
met("gart-mandrake-male",343821,"dp/original/DP327846.jpg",series="Herbarius / Gart der Gesundheit (Augsburg: Hans Schönsperger, 1485)",title="Mandragora (male mandrake)",
    plant="mandrake",latin="Mandragora officinarum",signs=["scorpio","capricorn"],artist="Anonymous; printer Hans Schönsperger the Elder",date="1485",
    medium="hand-coloured woodcut",line_art=True,colour=True,tier="SR",notes="Male mandrake: a naked man with a leaf-crown and yellow fruits, hand-coloured. Pair with the female for a two-card SR. Text block beside figure.")
met("gart-onion",343821,"dp/original/DP327843.jpg",series="Herbarius / Gart der Gesundheit (Augsburg: Hans Schönsperger, 1485)",title="Cepe (onion)",
    plant="onion",latin="Allium cepa",signs=["aries"],artist="Anonymous; printer Hans Schönsperger the Elder",date="1485",medium="hand-coloured woodcut",line_art=True,colour=True,tier="C",
    notes="Naive bulb with flower ball; Culpeper: onion under Mars. Filler.")
met("gart-white-lily",357167,"dp/original/DP818920.jpg",series=GART,title='White Lily, from "Gart der Gesundheit"',plant="white lily (Madonna lily)",latin="Lilium candidum",
    signs=["cancer"],artist="Anonymous, German, 15th c.",date="1485",medium="hand-coloured woodcut",line_art=True,colour=True,tier="GR",
    notes="Single detached leaf, centred lily with text beneath; strong. Culpeper: lilies are under the Moon.")
met("brunfels-met-plantain",338754,"dp/original/MM3462.jpg",series="Otto Brunfels, Herbarum vivae eicones (1530), woodcuts by Hans Weiditz",title="Plantago rubea (plantain)",
    plant="plantain",latin="Plantago major",signs=["taurus","libra"],artist="Hans Weiditz (designer) for Otto Brunfels",date="1530",medium="woodcut",line_art=True,colour=False,tier="MR",
    notes="Single loose page; Weiditz's naturalistic woodcut with wilted leaf. Culpeper: plantain under Venus. Grey-scale scan, crisp.")
# Mughal
met("mughal-dianthus",838375,"is/original/DP-32122-001.jpg",series="Mughal botanical paintings (Shah Jahan period)",title="Botanical Painting: Dianthus",plant="carnation / pink",latin="Dianthus",
    signs=["sagittarius"],artist="Mughal court artist (unidentified)",date="ca. 1630",medium="watercolour",line_art=False,colour=True,tier="GR",
    notes="Opaque colour on paper with gold-flowered border; single plant, centred, portrait. Carnation = classic Sagittarius flower.")
met("mughal-geranium",838376,"is/original/DP-32123-001.jpg",series="Mughal botanical paintings (Shah Jahan period)",title="Botanical Painting: Composite Flower",plant="cranesbill / geranium (as it appears)",latin="Geranium sp.? (Met calls it 'composite flower')",
    signs=["aries"],artist="Mughal court artist (unidentified)",date="ca. 1630",medium="watercolour",line_art=False,colour=True,tier="GR",
    notes="Met title is 'Composite Flower' — the painting looks like a pink geranium/cranesbill but may be a composite/invented flower. Single plant, border.")
met("mughal-flower-studies",825613,"is/original/DP-28148-001.jpg",series="Mughal flower studies",title="Flower Studies",plant="mixed flowers (tulip, iris, narcissus, etc.)",latin="various",
    signs=["aquarius","pisces"],artist="Mughal artist (unidentified)",date="ca. 1650",medium="ink drawing",line_art=True,colour=False,tier="MR",
    notes="Sheet of ink pattern-book flower sketches (landscape, busy); good source for small line motifs/borders rather than a hero image.")
# AIC
aic("gart-thistle-aic",129332,"679849bc-b835-625e-355f-d35677c3e186",series="Gart der Gesundheit (1485), leaf from 'Woodcuts from Books of the 15th Century' (portfolio 1929)",title="Thistle (recto) and Thistle buds (verso)",
    plant="thistle",latin="Carduus / Cirsium",signs=["aries"],artist="Erhard Reuwich (attributed)",date="1485",medium="hand-coloured woodcut",line_art=True,colour=True,tier="GR",
    notes="Hand-coloured thistle woodcut. Culpeper puts thistles under Mars (Carduus benedictus 'Mars, under Aries'). Strong Aries hero.")
aic("gart-hazelwort-aic",129316,"2ca538aa-8444-0455-c8ce-721a7bc78feb",series="Gart der Gesundheit (1487), leaf from 'Woodcuts from Books of the 15th Century' (portfolio 1929)",title="Hazelwort, Plate 16",
    plant="asarabacca / hazelwort",latin="Asarum europaeum",signs=["aries"],artist="Unknown artist",date="1487",medium="woodcut",line_art=True,colour=False,tier="C",notes="Woodcut with rubricated letterpress. Culpeper: asarabacca under Mars.")
aic("gart-figwort-aic",129311,"6e775de6-652a-f4e7-19d8-5a3763d9696c",series="Gart der Gesundheit (c.1499), leaf from 'Woodcuts from Books of the 15th Century' (portfolio 1929)",title="Figwort (recto), and Bloodroot (verso)",
    plant="figwort",latin="Scrophularia",signs=["taurus","libra"],artist="Unknown artist",date="c. 1499",medium="hand-coloured woodcut",line_art=True,colour=True,tier="C",notes="Culpeper: figwort under Venus.")
aic("bradbury-moonwort-aic",13634,"4d8de3dd-914a-a029-b9bb-4a6afd643d0b",series="Henry Bradbury / Thomas Moore, The Ferns of Great Britain and Ireland, nature-printed (1855)",title="Nature Print of Moonwort and Adder's Tongue Ferns, plate 51",
    plant="moonwort & adder's-tongue fern",latin="Botrychium lunaria; Ophioglossum vulgatum",signs=["cancer","gemini"],artist="Henry Bradbury (nature printer)",date="1855",medium="nature print",line_art=False,colour=True,tier="SR",
    notes="Nature printing from an electrotyped lead impression of the real plant. Culpeper: moonwort under the Moon; adder's tongue 'under the dominion of the Moon in Cancer' — a perfect Cancer card.")
aic("hatton-fern-cyanotype",125577,"047e93a7-0ee1-0b36-7ef0-db30bf5badca",series="Hatton Fern Album",title="Untitled (Fern Study), c. 1850",plant="fern",latin="Filicopsida",signs=["gemini"],
    artist="Unknown",date="c. 1850",medium="cyanotype",line_art=False,colour=True,tier="UR",notes="Anonymous fern photogram from an album; check crop.")

# ---------------- Ettingshausen & Pokorny, Physiotypia plantarum austriacarum (nature prints) ----------------
PHY="Ettingshausen & Pokorny, Physiotypia plantarum austriacarum (Vienna: k.k. Hof- und Staatsdruckerei; 1856 folio, this copy the 1873 atlas)"
PHYL="Public domain. The BHL considers that this work is no longer under copyright protection. (archive.org possible-copyright-status)"
def phy(id,ident,n,vol,**kw):
    E(id,f"https://archive.org/download/{ident}/page/{n}_w1400.jpg",series=PHY,artist="Constantin von Ettingshausen & Alois Pokorny (nature-printed by Alois Auer's process)",
      date="1856 (atlas issue dated 1873)",medium="nature print",line_art=True,colour=True,institution="Internet Archive / Biodiversity Heritage Library (Harvard University Botany Libraries copy)",
      licence=PHYL,page_url=f"https://archive.org/details/{ident}/page/{n}/mode/1up",**kw)
F="physiotypiaplanatlaettif"; V2="physiotypiaplanatlaetti"
phy("phys-equisetum",F,"n14","1",title="Equisetum arvense (Taf. 3?)",plant="field horsetail",latin="Equisetum arvense",signs=["virgo","capricorn"],tier="UR",notes="Sepia nature print, jointed stems + fertile cones; ghostly and strange. Book page with gutter — crop.")
phy("phys-harts-tongue",F,"n42","1",title="Scolopendrium officinarum",plant="hart's-tongue fern",latin="Asplenium scolopendrium",signs=["gemini"],tier="UR",notes="Strap-shaped fronds with visible venation. Culpeper: hart's-tongue under Jupiter.")
phy("phys-aspidium-aculeatum",F,"n54","1",title="Aspidium aculeatum β Swartzianum",plant="prickly shield fern",latin="Polystichum aculeatum",signs=["gemini"],tier="SR",notes="Two big bold fern fronds, the strongest fern plate in v.1; vein detail perfect for foil.")
phy("phys-aspidium-dilatatum",F,"n74","1",title="Aspidium spinulosum γ dilatatum",plant="broad buckler fern",latin="Dryopteris dilatata",signs=["gemini"],tier="UR",notes="Single big triangular frond, centred — ideal card fill.")
phy("phys-osmunda",F,"n82","1",title="Osmunda regalis",plant="royal fern",latin="Osmunda regalis",signs=["gemini","leo"],tier="UR",notes="Pinnate frond. 'Royal' fern — Leo crossover.")
phy("phys-lycopodium",F,"n90","1",title="Lycopodium selago (fig. 1–4) [plate also shows clubmoss fans]",plant="fir clubmoss",latin="Huperzia selago",signs=["capricorn","gemini"],tier="MR",notes="Odd fan/coral-like clubmoss forms; very unusual graphic plate.")
phy("phys-bromus",F,"n134","1",title="Bromus sterilis",plant="barren brome (grass)",latin="Bromus sterilis",signs=["virgo"],tier="C",notes="Nodding grass panicles; stand-in for grain/Virgo.")
phy("phys-anthoxanthum",F,"n210","1",title="Anthoxanthum odoratum (fig. 1–2)",plant="sweet vernal grass",latin="Anthoxanthum odoratum",signs=["virgo"],tier="C",notes="Grass with spike heads — wheat-like silhouette, Virgo.")
phy("phys-hemerocallis",V2,"n114","2",title="Hemerocallis flava (fig. 1–3)",plant="yellow day-lily",latin="Hemerocallis lilioasphodelus",signs=["leo","cancer"],tier="UR",notes="Lily flowers with roots; elegant.")
phy("phys-convallaria-latifolia",V2,"n122","2",title="Convallaria latifolia",plant="broad-leaved Solomon's seal (Convallaria group)",latin="Polygonatum latifolium",signs=["gemini","taurus"],tier="C",notes="Arching stem with hanging bells; lily-of-the-valley relative (Convallaria in old sense).")
phy("phys-convallaria-verticillata",V2,"n126","2",title="Convallaria verticillata",plant="whorled Solomon's seal",latin="Polygonatum verticillatum",signs=["gemini"],tier="C",notes="Symmetrical whorled leaves, very graphic 'spine' shape.")
phy("phys-iris",V2,"n142","2",title="Iris Pseud-Acorus (fig. 1–2)",plant="yellow flag iris",latin="Iris pseudacorus",signs=["aquarius","gemini","pisces"],tier="UR",notes="Blade leaves + flowers; translucent petals show veins. Culpeper: flower-de-luce under the Moon.")
phy("phys-crocus",V2,"n154","2",title="Crocus sativus (fig. 1–3), C. vernus (fig. 4–7)",plant="saffron crocus & spring crocus",latin="Crocus sativus; C. vernus",signs=["leo"],tier="MR",notes="Seven small corm plants in two rows (multi-specimen). Culpeper: saffron is 'an herb of the Sun, and under the Lion'.")
phy("phys-leucojum",V2,"n158","2",title="Leucojum vernum (fig. 1–3)",plant="spring snowflake",latin="Leucojum vernum",signs=["capricorn","aquarius"],tier="UR",notes="Snowdrop look-alike (snowflake); the closest to snowdrop in this volume.")
phy("phys-narcissus",V2,"n162","2",title="Narcissus incomparabilis (fig. 1–2), N. radiiflorus (fig. 3)",plant="daffodil / narcissus",latin="Narcissus × incomparabilis; N. radiiflorus",signs=["pisces","sagittarius"],tier="UR",notes="Three narcissus specimens with bulbs.")
phy("phys-orchis-militaris",V2,"n166","2",title="Orchis militaris (fig. 1–3)",plant="military orchid",latin="Orchis militaris",signs=["aquarius"],tier="UR",notes="Three orchid spikes with leaf rosettes.")
phy("phys-orchid-2",V2,"n178","2",title="Himantoglossum hircinum (fig. 1–2)",plant="lizard orchid",latin="Himantoglossum hircinum",signs=["aquarius","capricorn"],tier="UR",notes="Tall spikes of ribbon-tongued flowers — bizarre. 'hircinum' = smelling of goat → Capricorn crossover.")
phy("phys-arum",V2,"n202","2",title="Arum italicum (fig. 1–3)",plant="Italian lords-and-ladies (arum)",latin="Arum italicum",signs=["scorpio"],tier="MR",notes="Arrow-shaped veined leaves and spathe; poisonous arum — Scorpio.")

# ---------------- Leonhart Fuchs, De historia stirpium (1542) ----------------
FU="Leonhart Fuchs, De historia stirpium commentarii insignes (Basel: Isingrin, 1542)"
FUA="Albrecht Meyer (drawings), Heinrich Füllmaurer (transfer to block), Veit Rudolph Speckle (cutter)"
def fu(id,src,title,plant,lat,signs,tier,notes,colour=False,**kw):
    E(id,src,series=FU+(" — hand-coloured copy" if colour else " — uncoloured outline woodcuts"),title=title,plant=plant,latin=lat,signs=signs,
      artist=FUA,engraver="Veit Rudolph Speckle",date=kw.pop("date","1542"),medium="hand-coloured woodcut" if colour else "woodcut",line_art=True,colour=colour,tier=tier,notes=notes,**kw)
P="File:De historia stirpium commentarii insignes (Page %s).jpg"
fu("fuchs-aquilegia",P%"102) (9367454932","Aquilegia",'columbine',"Aquilegia vulgaris",["taurus","libra"],"MR","Pure outline woodcut, page show-through faint. Culpeper: columbine under Venus.")
fu("fuchs-geranium",P%"206) (9367532358","Geranium",'cranesbill / geranium',"Geranium sp.",["aries"],"MR","Outline woodcut; geranium = Aries in modern lists.")
fu("fuchs-chamomile",P%"26) (9364625275","Chamaemelum",'chamomile',"Matricaria / Anthemis",["leo"],"MR","Daisy heads, clean line. Culpeper: camomile under the Sun.")
fu("fuchs-zea-spelt",P%"283) (9367598590","Zea prima (spelt)",'spelt wheat',"Triticum spelta",["virgo"],"MR","Single tall ear of grain, sparse — wheat for Virgo. Lots of empty page; crop tight.")
fu("fuchs-viola-martia",P%"314) (9364840189","Viola martia (purple violet)",'violet',"Viola odorata",["taurus","libra"],"C","Small violet plant, sparse. Culpeper: violets 'a fine pleasing plant of Venus'.")
fu("fuchs-cucurbita",P%"368) (9367656158","Cucurbita (gourd)",'gourd',"Lagenaria siceraria",["cancer"],"C","Big trailing gourd vine, busy whole-page woodcut. Culpeper: gourds under the Moon.")
fu("fuchs-caryophyllata",P%"385) (9367667178","Caryophyllata (avens / herb bennet)",'wood avens',"Geum urbanum",["sagittarius"],"C","Clove-scented root (caryophyllata = clove-plant). Culpeper: avens under Jupiter.")
fu("fuchs-brassica",P%"416) (9364910597","Brassica (cabbage)",'cabbage',"Brassica oleracea",["cancer"],"C","Giant single cabbage head on a stem — odd, bold graphic. Culpeper: cabbage under the Moon.")
fu("fuchs-artemisia",P%"45) (9367418322","Artemisia (mugwort)",'mugwort / wormwood family',"Artemisia vulgaris",["scorpio","cancer"],"MR","Culpeper: mugwort under Venus; wormwood (A. absinthium) under Mars — Artemisia is a classic Scorpio herb.")
fu("fuchs-viola-alba",P%"458) (9364937043","Viola alba (white stock / gilliflower)",'stock (gillyflower)',"Matthiola incana",["sagittarius","libra"],"C","Fuchs's 'viola alba' is a stock/gillyflower — clove-pink family association (Sagittarius).")
fu("fuchs-papaver",P%"520) (9367769656","Papaver (poppy)",'poppy',"Papaver somniferum",["pisces","cancer","taurus"],"UR","Opium poppy with big seed heads, elegant outline. Culpeper: poppy under the Moon.")
fu("fuchs-ocimum",P%"547) (9365004613","Ocimum (basil)",'basil',"Ocimum basilicum",["scorpio"],"MR","Culpeper: basil 'an herb of Mars, and under the Scorpion' — direct Scorpio hit.")
fu("fuchs-orchis-mas",P%"555) (9367791198","Orchis mas (male orchid)",'early purple orchid',"Orchis mascula",["aquarius"],"MR","Tall orchid spike with tubers ('testicles'). Culpeper: satyrion/orchis under Venus.")
for slug,f,title,plant,lat,signs,tier,note in [
 ("fuchs-orchis-foemina","File:Fuchs 556.jpg","Orchis foemina maior","orchid","Dactylorhiza / Orchis",["aquarius"],"UR","Very clean cleaned-up scan on white (no show-through) — best orchid for foil."),
 ("fuchs-triorchis","File:Fuchs 559.jpg","Triorchis serapias mas","orchid","Orchis sp.",["aquarius"],"MR","Clean white-ground outline."),
 ("fuchs-satyrium","File:Fuchs 712.jpg","Satyrium basilicum mas","orchid (Satyrium)","Orchis sp.",["aquarius","scorpio"],"MR","Clean outline; 'satyrion' — the aphrodisiac orchid."),
 ("fuchs-oak-bw","File:Leonhart Fuchs Eiche 1542.jpg","Quercus (oak)","oak","Quercus robur",["sagittarius"],"MR","Uncoloured oak tree with acorns; grey scan, 717x1200 only. Culpeper: oak under Jupiter."),
]:
    fu(slug,f,title,plant,lat,signs,tier,note)
for slug,f,title,plant,lat,signs,tier,note in [
 ("fuchs-col-chamaeleon","File:Albrecht Meyer05.jpg","Chamaeleon albus","carline thistle","Carlina acaulis / Atractylis gummifera",["aries"],"GR","Coloured: spiky thistle head on a huge carrot root — bizarre and gorgeous. LOW RES (500 px wide source)."),
 ("fuchs-col-iris","File:Albrecht Meyer17.jpg","Iris","purple iris","Iris germanica",["aquarius","gemini"],"GR","Coloured purple iris with rhizome. LOW RES (500 px)."),
 ("fuchs-col-oak","File:Albrecht Meyer18.jpg","Quercus","oak","Quercus robur",["sagittarius"],"MR","Coloured oak. LOW RES (500 px)."),
 ("fuchs-col-poppy","File:Albrecht Meyer19.jpg","Papaver erraticum","red corn poppy","Papaver rhoeas",["taurus","cancer","pisces"],"GR","Coloured red poppies. LOW RES (500 px)."),
 ("fuchs-col-rose","File:Albrecht Meyer20.jpg","Rosa","rose (white and red)","Rosa sp.",["taurus","libra"],"GR","Coloured rose bush with red & white blooms. LOW RES (500 px). Culpeper: red rose Jupiter, damask Venus, white Moon."),
 ("fuchs-col-acanthus","File:Albrecht Meyer21.jpg","Acanthus","bear's breeches","Acanthus mollis",["cancer"],"GR","Coloured acanthus spike. LOW RES (500 px). Acanthus is on the Cancer list."),
 ("fuchs-col-peony","File:Albrecht Meyer24.jpg","Paeonia foemina","peony","Paeonia officinalis",["leo","scorpio"],"GR","Coloured peony with seed pod. LOW RES (500 px). Culpeper: peony 'a medicinal plant under the Sun... in Leo'."),
 ("fuchs-col-chilli","File:Langer Indianischer Pfeffer Leonhart Fuchs 1543.jpg","Siliquastrum (Langer Indianischer Pfeffer) — from New Kreüterbuch 1543","chilli pepper","Capsicum annuum",["aries"],"UR","Coloured fiery red chillies — one of the earliest European chilli images. Mars/Aries fire. 1074x1890.",),
 ("fuchs-col-lily","File:Lilium bulbiferum Leonhart Fuchs 1543.jpg","Lilium bulbiferum (fire lily) — New Kreüterbuch 1543","orange / tiger-type lily","Lilium bulbiferum",["aries","leo"],"UR","Coloured orange lily — stand-in for tiger lily (Aries). 604x1436, narrow."),
 ("fuchs-col-sempervivum","File:Leonhart Fuchs New Kreuterbuch Plate 17.jpg","Plate 17 — Aizoon (houseleek / Sempervivum) — New Kreüterbuch 1543","houseleek","Sempervivum tectorum",["capricorn","scorpio"],"MR","Strange tall coloured rosette column. Culpeper: houseleek under Jupiter. 2475x3976."),
]:
    fu(slug,f,title,plant,lat,signs,tier,note,colour=True,date="1542/1543")

# ---------------- Dodoens, Cruydeboeck (1554), coloured ----------------
DO="Rembert Dodoens, Cruÿdeboeck (Antwerp: Jan van der Loe, 1554), hand-coloured woodcuts (many blocks after Fuchs)"
for slug,f,title,plant,lat,signs,tier,note in [
 ("dodoens-belladonna","File:Groote Nascaye 478 Dodoens 1554.png","Solanum lethale — Groote Nascaye","deadly nightshade / belladonna","Atropa belladonna",["scorpio","capricorn"],"SR","Very dark near-black coloured woodcut of 'lethal nightshade' — sinister, perfect Scorpio/Capricorn. Culpeper: deadly nightshade under Saturn."),
 ("dodoens-tomato","File:Gulden appelen 471 Dodoens 1554.png","Poma amoris — Gulden appelen (love apples)","tomato ('love apple')","Solanum lycopersicum",["taurus","libra"],"GR","Early European tomato; 'poma amoris' = apples of love → Venus signs."),
 ("dodoens-henbane","File:Geele Bilsen 481 Dodoens 1554.png","Hyoscyamus luteus — Geele Bilsen","yellow henbane (wild tobacco)","Nicotiana rustica",["scorpio"],"MR","Poison plant. Culpeper: henbane under Saturn."),
 ("dodoens-sorghum","File:Torcksch Coren 506 Dodoens 1554.png","Milium Indicum — Torcksch Coren","sorghum ('Turkish corn')","Sorghum bicolor",["virgo"],"MR","Grain with red/yellow plumes — harvest/Virgo."),
 ("dodoens-gourd","File:Groote Cauwoorden 630 Dodoens 1554.png","Cucurbita camerariae maior — Groote Cauwoorden","gourd","Lagenaria siceraria",["cancer"],"C","Coloured gourd vine."),
 ("dodoens-barberry","File:Sauseboom 740 Dodoens 1554.png","Oxyacantha — Sauseboom","barberry","Berberis vulgaris",["aries"],"C","Thorny shrub; Culpeper: barberry under Mars."),
]:
    E(slug,f,series=DO,title=title,plant=plant,latin=lat,signs=signs,artist="Pieter van der Borcht and others (after Fuchs's artists)",date="1554",
      medium="hand-coloured woodcut",line_art=True,colour=True,tier_idea=None or tier,tier=tier,notes=note) if False else E(slug,f,series=DO,title=title,plant=plant,latin=lat,signs=signs,artist="Pieter van der Borcht and others (blocks largely after Fuchs)",date="1554",medium="hand-coloured woodcut",line_art=True,colour=True,tier=tier,notes=note)
for slug,f,note in [("culpeper1814-plate-a","File:Culpeper's complete herbal BHL4747040.jpg","Busy grid of ~30 small hand-coloured herbs; useful as a pattern/border sheet, not a hero image. Culpeper's text assigns each plant a planet (e.g. thistle–Mars, rose–Venus/Jupiter/Moon, marigold–Sun)."),
                    ("culpeper1814-plate-b","File:Culpeper's complete herbal BHL4747047.jpg","Busy grid incl. mushrooms; pattern sheet.")]:
    E(slug,f,series="Culpeper's Complete Herbal (London: Richard Evans, 1814), 'Herb illustrations alphabetically arranged'",title="Plate of herbs",plant="mixed herbs",latin="various",signs=["virgo","gemini"],
      artist="Unknown engraver for Richard Evans",date="1814",medium="hand-coloured engraving",line_art=True,colour=True,tier="C",notes=note)

# ---------------- Zippel & Bollmann wall charts ----------------
ZB="Hermann Zippel & Carl Bollmann, Ausländische Kulturpflanzen in farbigen Wandtafeln (Braunschweig: Vieweg, 1876–97 teaching wall charts)"
for slug,f,title,plant,lat,signs,tier,note in [
 ("zippel-cotton","File:Ausländische Kulturpflanzen00.png","Krautige Baumwolle (herbaceous cotton), Tafel 1","cotton","Gossypium herbaceum",["virgo","gemini"],"SR","Black-ground chromolithograph chart — the boldest, most graphic image in the set (yellow flowers, cut fruit, cotton boll on black). Only 640x901 on Commons — LOW RES, look for a better scan."),
 ("zippel-sago-palm","File:Plant Tafel 1a.png","Grossblättriger Sagobaum, chart","sago palm","Metroxylon sagu",["leo"],"GR","Huge 8000px scan; single palm with dissections; portrait."),
 ("zippel-coconut","File:Plant Tafel 3a.png","Echte Kokospalme, chart","coconut palm","Cocos nucifera",["pisces","cancer"],"GR","Single coconut palm with giant cut nut; portrait."),
 ("zippel-saffron-pineapple","File:Plant Tafel 4a.png","Echter Safran, Ananas, Amerikanische Agave, chart","saffron crocus, pineapple, agave","Crocus sativus; Ananas comosus; Agave americana",["leo","scorpio"],"MR","Landscape, three plants — crop saffron crocus (Leo: Culpeper 'herb of the Sun, under the Lion') or agave (Scorpio, succulent)."),
 ("zippel-banana","File:Plant Tafel 5a.png","Gemeine Banane, chart","banana","Musa × paradisiaca",["leo"],"MR","Portrait banana plant with fruit and flower details."),
 ("zippel-pandanus","File:Plant Tafel 6a.png","Wohlriechender Schraubenbaum & others, chart","screw pine (pandanus) and others","Pandanus odorifer",["scorpio"],"C","Landscape, busy, multi-plant."),
 ("zippel-breadfruit","File:Plant Tafel 8a.png","Echter Brotfruchtbaum, chart","breadfruit","Artocarpus altilis",["virgo","cancer"],"GR","Portrait, bold single branch with big green fruit."),
]:
    E(slug,f,series=ZB,title=title,plant=plant,latin=lat,signs=signs,artist="Carl Bollmann (painter) / Hermann Zippel (text)",date="1876–1897 (Commons: 1880)",
      medium="chromolithograph (wall chart)",line_art=False,colour=True,tier=tier,notes=note+" RIGHTS FLAG: Zippel d. 1902; Carl Bollmann's death date not confirmed — published pre-1931 so US-safe; Commons tags PD.")

# ---------------- Kniphof, Botanica in originali (nature prints, hand-coloured) ----------------
KN="Johann Hieronymus Kniphof, Botanica in originali seu herbarium vivum (Halle: Trampe, 1757–64; nature prints, hand-coloured)"
for slug,f,title,plant,lat,signs,tier,note,colour in [
 ("kniphof-title-thistle","File:Herbarium vivum03.jpg","Title page with thistle (Centuria)","thistle","Carduus / Onopordum",["aries"],"SR","Title page: printed title framed by coloured nature-printed thistle and plants — bold and unusual.",True),
 ("kniphof-title-vol10","File:Botanica in originali seu herbarium vivum - Kniphof - ed. 3, vol. 10, 1763 (title page).jpg","Title page vol. 10 (Centuria X), 1763","mixed (flower, star-shaped blooms)","various",["aquarius"],"UR","Title page with nature-printed flowers around text; 2172x3561.",True),
 ("kniphof-passionflower-title","File:Kniphof2.JPG","Title page with passion flower (Centuria II)","passion flower","Passiflora caerulea",["aquarius"],"SR","Blue passion flower above the title, red flowers below. Photo of book by a Commons user (2006), released PD; 702x1024 LOW RES.",True),
 ("kniphof-inula","File:Kniphof6.JPG","Inula (elecampane)","elecampane (yellow aster)","Inula helenium",["virgo"],"UR","Big yellow aster-like flower — Virgo's aster. Culpeper: elecampane under Mercury. Book photo, 668x1024 LOW RES.",True),
 ("kniphof-lychnis-red","File:Kniphof7.JPG","Lychnis / red campion type","red campion (Lychnis)","Lychnis sp.",["aries"],"MR","Red flowers, nature-printed leaves. Book photo, LOW RES.",True),
 ("kniphof-aquilegia-1747","File:Kniphof 1747 Aquilegia sylvestris pl 488.png","Aquilegia sylvestris, pl. 488 (1747 edition)","columbine","Aquilegia vulgaris",["taurus","libra"],"MR","Uncoloured grey nature print — ghostly real-leaf texture.",False),
]:
    E(slug,f,series=KN,title=title,plant=plant,latin=lat,signs=signs,artist="Johann Hieronymus Kniphof (with printer J. G. Trampe)",date="1757–64" if "1747" not in title else "1747",
      medium="nature print",line_art=True,colour=colour,tier=tier,notes=note)

# ---------------- Bradbury sea-weeds ----------------
BR="Henry Bradbury / William Grosart Johnstone & Alexander Croall, The Nature-Printed British Sea-Weeds (London: Bradbury & Evans, 1859–60)"
for slug,f,title,lat,tier,note in [
 ("bradbury-ascophyllum","File:Ascophyllum nodosum nature-print by Henry Bradbury.jpg","Ascophyllum nodosum (knotted wrack)","Ascophyllum nodosum","SR","Black fronds with golden-yellow bladders on white — striking, graphic; 2322x3546."),
 ("bradbury-cystoseira","File:Cystoseyra.jpg","Cystoseira (nature print)","Cystoseira sp.","UR","Fine black lacy seaweed; 755x1200. Commons date says 'edition 1868'."),
 ("bradbury-laminaria","File:Laminaria -Nature print.jpg","Laminaria (nature print)","Laminaria sp.","UR","Olive kelp ribbons; 676x1200."),
]:
    E(slug,f,series=BR,title=title,plant="seaweed (alga)",latin=lat,signs=["pisces"],artist="Henry Bradbury (nature printer)",date="1859–60",medium="nature print",line_art=False,colour=True,tier=tier,notes=note)

# ---------------- Blackwell, A Curious Herbal (via Amgueddfa Cymru) ----------------
for slug,f,title,plant,lat,signs,note in [
 ("blackwell-dandelion","File:Amgueddfa Cymru - Dandelion - 88234.jpeg","Dandelion","dandelion","Taraxacum officinale",["sagittarius"],"Hand-coloured engraving with root, flowers and seed clock; single plant, portrait. Culpeper: dandelion 'under the dominion of Jupiter' — Sagittarius."),
 ("blackwell-red-poppy","File:Amgueddfa Cymru - Red Poppy - 88236.jpeg","Red Poppy","corn poppy","Papaver rhoeas",["taurus","cancer","pisces"],"Single red poppy, elegant, lots of white space. Culpeper: poppy under the Moon."),
]:
    E(slug,f,series="Elizabeth Blackwell, A Curious Herbal (London, 1737–39)",title=title,plant=plant,latin=lat,signs=signs,artist="Elizabeth Blackwell (drew, engraved and coloured)",
      date="1737–39",medium="hand-coloured engraving",line_art=True,colour=True,tier="GR",notes=note,via="Amgueddfa Cymru – Museum Wales")

# ---------------- Atkins ferns ----------------
E("atkins-ferns-nga","File:Anna Atkins, Ferns. Specimen of Cyanotype, 1840s, NGA 136477.jpg",series="Anna Atkins, fern cyanotypes (1840s)",title="Ferns. Specimen of Cyanotype",
  plant="fern",latin="Filicopsida",signs=["gemini"],artist="Anna Atkins",date="1840s",medium="cyanotype",line_art=False,colour=True,tier="SR",
  notes="National Gallery of Art (Washington) open-access image via Commons. Several fern fronds in white on blue — best Gemini secret-rare candidate.",via="National Gallery of Art")
E("atkins-foreign-ferns","File:Anna Atkins - Foreign Ferns - Google Art Project.jpg",series="Anna Atkins & Anne Dixon, Cyanotypes of British and Foreign Ferns (1853)",title="Foreign Ferns",
  plant="fern",latin="Filicopsida",signs=["gemini"],artist="Anna Atkins",date="1845–55",medium="cyanotype",line_art=False,colour=True,tier="UR",
  notes="Google Art Project scan (source museum per Commons page — check); Commons tag PD-Art.")
E("atkins-scolopendrium-cma","https://openaccess-cdn.clevelandart.org/1995.26/1995.26_print.jpg",series="Anna Atkins & Anne Dixon, Cyanotypes of British and Foreign Ferns (1852–54)",title="Scolopendrium Vulgare",
  plant="hart's-tongue fern",latin="Asplenium scolopendrium",signs=["gemini"],artist="Anna Atkins",date="1852–54",medium="cyanotype",line_art=False,colour=True,tier="UR",
  institution="Cleveland Museum of Art",licence="CC0 (Cleveland Museum of Art Open Access)",page_url="https://clevelandart.org/art/1995.26",
  notes="Strap fronds in white on blue. Culpeper: hart's-tongue under Jupiter.")

# ---------------- Karl Blossfeldt ----------------
BL="Karl Blossfeldt, Urformen der Kunst (Berlin: Wasmuth, 1928) / related prints"
BLR=" RIGHTS: Blossfeldt d. 1932 → EU/life+70 PD since 2003; Urformen published 1928 → US PD since 1 Jan 2024. Commons tags PD."
for slug,f,title,plant,lat,signs,tier,note,src in [
 ("blossfeldt-dipsacus","File:Blossfeldt - Dipsacus laciniatus, 84.XM.142.3.jpg","Dipsacus laciniatus (cut-leaved teasel)","teasel","Dipsacus laciniatus",["aries"],"SR","Getty Museum gelatin silver print (84.XM.142.3), 4767x6224. Spiky sculptural teasel — Aries/thistle family look. Gelatin silver print, not the 1928 book gravure: an unpublished print by an author d. 1932 is PD in US since 2003.","Getty Museum (Open Content) via Commons"),
 ("blossfeldt-impatiens","File:Blossfeldt - Impatiens glandulifera, 84.XM.142.4.jpg","Impatiens glandulifera (Himalayan balsam)","Himalayan balsam","Impatiens glandulifera",["gemini","aquarius"],"UR","Getty print 84.XM.142.4, hi-res.","Getty Museum (Open Content) via Commons"),
 ("blossfeldt-acanthus","File:Karl Blossfeldt. Acanthus mollis, 1928.jpg","Acanthus mollis (bear's breeches), 1928","acanthus","Acanthus mollis",["cancer"],"SR","Bract/flower column magnified — architectural; acanthus is a Cancer plant. 4798x6220.","Commons (source per file page)"),
 ("blossfeldt-cucurbita","File:Karl Blossfeldt. Cucurbita, 1928.jpg","Cucurbita (pumpkin tendril), 1928","pumpkin tendril","Cucurbita",["cancer","virgo"],"UR","Coiled tendril — abstract spiral. 4874x6203.","Commons (source per file page)"),
 ("blossfeldt-adiantum","File:Karl Blossfeldt Adiantum pedatum 1928.jpg","Adiantum pedatum (maidenhair fern), 1928","maidenhair fern","Adiantum pedatum",["gemini"],"SR","Unfurling maidenhair fronds like a hand/crozier; maidenhair is on Gemini's list. Culpeper: maidenhair under Mercury. 900x1206.","Commons"),
 ("blossfeldt-eryngium","File:Blossfeldt - Eryngium bourgatii, 16095.jpg","Eryngium bourgatii (sea holly)","sea holly","Eryngium bourgatii",["aries","pisces"],"UR","Spiny thistle-like star — Aries; 'sea' holly can double for Pisces. 957x1200.","Commons"),
 ("blossfeldt-equisetum","File:Blossfeldt - Equisetum hyemale, 16168.jpg","Equisetum hyemale (rough horsetail)","horsetail","Equisetum hyemale",["capricorn"],"MR","Segmented columns like architecture; Saturnine. 952x1200.","Commons"),
]:
    E(slug,f,series=BL,title=title,plant=plant,latin=lat,signs=signs,artist="Karl Blossfeldt",date="1928 (photographed c.1915–1925)",medium="photogravure" if "1928" in title else "photograph (gelatin silver print)",
      line_art=False,colour=False,tier=tier,notes=note+BLR,via=src)

# ---------------- Ernst Haeckel, Kunstformen der Natur (1899–1904) ----------------
HK="Ernst Haeckel, Kunstformen der Natur (Leipzig: Bibliographisches Institut, 1899–1904)"
for slug,f,title,plant,lat,signs,tier,note in [
 ("haeckel-orchidae","File:Haeckel Orchidae.jpg","Plate 74: Orchidae","orchids","Orchidaceae",["aquarius"],"SR","Symmetrical colour lithograph of orchid flowers arranged like jewels — the Aquarius hero."),
 ("haeckel-nepenthaceae","File:Haeckel Nepenthaceae.jpg","Plate 62: Nepenthaceae","pitcher plants","Nepenthes",["scorpio"],"SR","Carnivorous pitcher plants — deadly, strange, Scorpio. Colour lithograph."),
 ("haeckel-filicinae","File:Haeckel Filicinae.jpg","Plate 92: Filicinae","ferns","Filicinae",["gemini"],"UR","Fern fronds, croziers and sori in ornamental symmetry; mostly monochrome — good line source."),
 ("haeckel-filicinae-2","File:Haeckel Filicinae 92.jpg","Plate 92: Filicinae (alt. scan)","ferns","Filicinae",["gemini"],"UR","Alternative scan of plate 92 (check whether this is a different plate)."),
 ("haeckel-florideae","File:Haeckel Florideae.jpg","Plate 65: Florideae","red seaweeds","Florideae (Rhodophyta)",["pisces"],"SR","Red algae arranged ornamentally — colour."),
 ("haeckel-fucoideae","File:Haeckel Fucoideae.jpg","Plate 15? / Fucoideae","brown seaweeds","Fucoideae (Phaeophyceae)",["pisces"],"UR","Brown wracks and kelps, ornamental."),
 ("haeckel-siphoneae","File:Haeckel Siphoneae.jpg","Plate 64: Siphoneae","green algae (siphonous)","Siphonales (Caulerpa, Acetabularia...)",["pisces"],"UR","Green algae incl. Acetabularia 'mermaid's wine-glass' — alien forms."),
 ("haeckel-muscinae","File:Haeckel Muscinae.jpg","Plate 72: Muscinae","mosses","Bryophyta",["capricorn","virgo"],"MR","Moss capsules, symmetrical, mostly line."),
 ("haeckel-lichenes","File:Haeckel Lichenes.jpg","Plate 83: Lichenes","lichens","Lichenes",["capricorn"],"MR","Lichens — Saturnine slow growth on stone (Capricorn)."),
 ("haeckel-hepaticae","File:Haeckel Hepaticae.jpg","Plate 82: Hepaticae","liverworts","Marchantiophyta",["cancer","virgo"],"MR","Liverworts, ornamental."),
]:
    E(slug,f,series=HK,title=title,plant=plant,latin=lat,signs=signs,artist="Ernst Haeckel (drawings); lithographs by Adolf Giltsch",engraver="Adolf Giltsch",date="1899–1904",
      medium="lithograph",line_art=True,colour=True,tier=tier,notes=note+" Haeckel d. 1919, Giltsch d. 1911 — PD.")

# ---------------- Medieval manuscript herbals (Pseudo-Apuleius / Medicina antiqua) ----------------
PA="Pseudo-Apuleius, Herbarius (manuscript herbal)"
for slug,f,ser,title,plant,lat,signs,date,tier,note in [
 ("apuleius-leiden-nymphaea","File:Leiden Nymphea.jpg",PA+" — Leiden, Universiteitsbibliotheek, MS Voss. Lat. Q. 9","Nymphaea","water lily","Nymphaea alba",["cancer","pisces"],"6th–7th century","SR","One of the oldest surviving herbal pictures; flat stylised water lily painted in an uncial manuscript. Culpeper: water lily under the Moon. 814x1220."),
 ("apuleius-leiden-dragontea","File:Leiden Dragontea.jpg",PA+" — Leiden MS Voss. Lat. Q. 9","Dracontea","dragon arum","Dracunculus vulgaris",["scorpio"],"6th–7th century","SR","'Dragon herb' painted with a serpent — snake + plant = perfect Scorpio. 897x1119."),
 ("apuleius-leiden-celandine","File:Leiden Caelidonia.jpg",PA+" — Leiden MS Voss. Lat. Q. 9","Caelidonia","greater celandine","Chelidonium majus",["leo"],"6th–7th century","GR","Celandine (Culpeper: 'an herb of the Sun, and under the celestial Lion'). 783x1070."),
 ("apuleius-leiden-leontopodium","File:Leontipodium Leiden.jpg",PA+" — Leiden MS Voss. Lat. Q. 9","Leontopodium","'lion's foot' (edelweiss/lady's mantle type)","Leontopodium? (identity uncertain)",["leo"],"6th–7th century","MR","'Lion's-foot' — name pun for Leo. 945x1335."),
 ("apuleius-kassel-mandragora","File:Kassel Mandragora.jpg",PA+" — Kassel, Universitätsbibliothek, 2° Ms. phys. et hist. nat. 10","Mandragora","mandrake","Mandragora officinarum",["scorpio","capricorn"],"9th century","GR","Carolingian mandrake drawing. 584x854 LOW RES."),
 ("apuleius-kassel-millefolium","File:Kassel millefolium.jpg",PA+" — Kassel 2° Ms. phys. et hist. nat. 10","Millefolium","yarrow","Achillea millefolium",["gemini"],"9th century","MR","Yarrow (Gemini list); Culpeper: yarrow under Venus. 655x1038 LOW RES."),
 ("medicina-antiqua-mandrake-harvest","File:Ernte eines Alrauns (Medicina antiqua).jpg","Medicina antiqua (Vienna, ÖNB, Codex Vindobonensis 93)","Harvesting a mandrake (dog pulls up the root)","mandrake","Mandragora officinarum",["scorpio"],"c. 1250","SR","Illuminated miniature: the mandrake (human-shaped) is pulled out by a tethered dog so the harvester avoids its deadly shriek. Peak 'strange' herbal lore. 2117x2871."),
 ("medicina-antiqua-mandrake-2","File:Alraunenernte (Medicina Antiqua).jpg","Medicina antiqua (Vienna, ÖNB, Codex Vindobonensis 93)","Mandrake harvest (second miniature)","mandrake","Mandragora officinarum",["scorpio","capricorn"],"first half 13th century","UR","Companion mandrake miniature. 1625x2449."),
 ("medicina-antiqua-moly","File:Kraut Moly und Allegorie.jpg","Medicina antiqua (Vienna, ÖNB, Codex Vindobonensis 93)","Herb Moly with allegorical figure","moly (Homer's magic herb)","'Moly' (legendary; often Allium moly)",["gemini","aquarius"],"c. 1250","UR","Hermes/Mercury's magic herb given to Odysseus — Mercury → Gemini; myth-heavy. 2071x2875."),
]:
    E(slug,f,series=ser,title=title,plant=plant,latin=lat,signs=signs,artist="Anonymous scribe/illuminator",date=date,medium="watercolour",line_art=False,colour=True,tier=tier,notes=note+" Manuscript painting (tempera/ink on parchment).")

# ---------------- Gerard's Herball ----------------
GE="John Gerard, The Herball, or Generall Historie of Plantes (London: John Norton, 1597)"
for slug,f,title,plant,lat,signs,tier,note in [
 ("gerard-narcissus","File:Narcissus serotinus - Gerard.jpg","Narcissus serotinus","late narcissus","Narcissus serotinus",["pisces","sagittarius"],"MR","Small woodcut on text page, 685x1165. Culpeper gives daffodil to Mars."),
 ("gerard-willow","File:Of sweete Willow, or Gaule - The Herball, or, Generall Historie of Plantes · 1597.jpg","Of sweete Willow, or Gaule","sweet gale (bog myrtle) / willow","Myrica gale",["pisces","cancer"],"C","Woodcut with text, 819x1076. Culpeper: willow is under the Moon."),
 ("gerard-corn","File:Corn ears and stalks LCCN2005680893.tif","Corn ears and stalks (Turkey wheat / maize) from Gerard 1597","maize ('Turkie wheat')","Zea mays",["virgo"],"MR","Library of Congress print of Gerard woodcut; LoC 'no known restrictions'. Corn/grain = Virgo."),
 ("gerard-goose-tree","File:Reproduction of print showing Goose tree LCCN2007686381.jpg","The Goose tree, Barnakle tree, or the tree bearing Geese (reproduction)","barnacle tree (legendary)","'Britannica concha anatifera' — legend",["pisces"],"SR","The famous Gerard woodcut of shells hanging from a tree and hatching into geese that drop into the sea — the ultimate strange herbal image, Pisces (sea/birth from water). This is a c.1915 photo reproduction held by Library of Congress (no known restrictions); original woodcut 1597. 6098x5000 landscape (two-page?) — crop."),
]:
    E(slug,f,series=GE,title=title,plant=plant,latin=lat,signs=signs,artist="Woodcuts largely from Tabernaemontanus' Eicones (1590), for John Gerard",date="1597",medium="woodcut",line_art=True,colour=False,tier=tier,notes=note)
fu("fuchs-col-maize","File:Albrecht Meyer16.jpg","Turcicum frumentum (Türkisch Korn)","maize ('Turkish corn')","Zea mays",["virgo"],"GR","One of the first European images of maize, coloured. LOW RES (500 px).",colour=True,date="1542/1543")
fu("fuchs-absinthium",P%"1) (9367390372","Absinthium vulgare (wormwood)","wormwood","Artemisia absinthium",["scorpio","aries"],"UR","Dense feathery wormwood; Culpeper: wormwood 'an herb of Mars'. Scorpio list plant.")
fu("fuchs-urtica",P%"106) (9364675527","Urtica mordax (stinging nettle)","stinging nettle","Urtica urens",["aries"],"UR","Clean nettle outline. Culpeper: nettle 'an herb of Mars' — Aries.")
fu("fuchs-atractylis",P%"121) (9367469428","Atractylis (distaff thistle)","distaff thistle","Carthamus lanatus",["aries"],"MR","Thistle outline — Aries.")
fu("fuchs-paeonia",P%"202) (9367529048","Paeonia (peony)","peony","Paeonia officinalis",["leo","scorpio"],"UR","Outline peony with big open bloom. Culpeper: peony under the Sun in Leo.")
fu("fuchs-laurus-alexandrina",P%"238) (9367559984","Laurus alexandrina (Alexandrian laurel)","Alexandrian laurel","Danae racemosa",["leo"],"C","Laurel-named plant (not true bay); Leo via laurel/victory.")
fu("fuchs-salvia",P%"248) (9367566842","Salvia (sage)","sage","Salvia officinalis",["sagittarius"],"UR","Bushy sage outline. Culpeper: 'Jupiter claims this' — Sagittarius.")
fu("fuchs-iris-bw",P%"317) (9364842437","Iris (outline)","iris","Iris germanica",["aquarius","gemini"],"MR","Uncoloured twin of the coloured Albrecht Meyer iris — perfect foil + colour pair.")
fu("fuchs-cassytha",P%"348) (9364862759","Cassytha (dodder)","dodder","Cuscuta",["scorpio","capricorn"],"MR","Parasitic dodder tangled round a stem — weird, snake-like line art. Culpeper: dodder under Saturn.")
fu("fuchs-hordeum",P%"438) (9367704490","Hordeum (barley)","barley","Hordeum vulgare",["virgo"],"MR","Single ear of barley — grain for Virgo; sparse, crop tight.")
fu("fuchs-papaver-erraticum",P%"516) (9367766600","Papaver erraticum (corn poppy)","corn poppy","Papaver rhoeas",["taurus","cancer","pisces"],"MR","Uncoloured twin of the coloured Meyer poppy.")
fu("fuchs-nerium",P%"541) (9367782610","Nerium (oleander)","oleander","Nerium oleander",["scorpio"],"C","Poisonous oleander, simple outline.")
fu("fuchs-filix-mas",P%"595) (9365038995","Filix mas (male fern)","male fern","Dryopteris filix-mas",["gemini"],"SR","Big bold fern fronds, the most graphic Fuchs outline — superb foil. Culpeper: ferns under Mercury.")

# ---------------- Wellcome Collection, Public Domain Mark items ----------------
def wel(id,iiif,work,imgid,**kw):
    E(id,f"https://iiif.wellcomecollection.org/image/{iiif}/full/full/0/default.jpg",dl=f"https://iiif.wellcomecollection.org/image/{iiif}/full/!1400,1400/0/default.jpg",
      institution="Wellcome Collection",licence="Public Domain Mark (PDM) — Wellcome Collection",page_url=f"https://wellcomecollection.org/works/{work}/images?id={imgid}",**kw)
wel("wellcome-mandrake-male-woodcut","L0008140","hppgsdcs","stz6kv3z",series="16th-c. herbal woodcut (Wellcome 'Mandrake: male', L0008140)",title="Mandrake: male (Mandragoras mas)",
    plant="mandrake",latin="Mandragora officinarum",signs=["scorpio","capricorn"],artist="Unknown (herbal woodcut; English text)",date="16th century",medium="woodcut",line_art=True,colour=False,tier="GR",
    notes="Bold black outline mandrake with forked root, beside blackletter text — crop text. Superb foil line art.")
wel("wellcome-mandrake-roots-human","V0025819ER","xk5w2beb","wsw47whn",series="18th-c. engraving (Wellcome V0025819ER)",title="Mandrake roots in human form; the mandrake plant; ginseng",
    plant="mandrake (fake 'mandrake' manikins)",latin="Mandragora officinarum / Bryonia roots",signs=["scorpio"],artist="Unknown engraver",date="18th century",medium="etching",line_art=True,colour=False,tier="SR",
    notes="Plate of carved root-manikins sold as mandrakes (bearded little men) plus the plant — deeply strange. Engraving.")
wel("bateman-plucking-mandrake","V0017244","eu4znf4w","eqgrg3r4",series="Robert Bateman, 'Three people plucking mandrake' (1870)",title="Three people plucking mandrake",
    plant="mandrake",latin="Mandragora officinarum",signs=["scorpio"],artist="Robert Bateman (1842–1922)",date="1870",medium="watercolour",line_art=False,colour=True,tier="SR",
    notes="Pre-Raphaelite gouache: three women at dusk pulling a mandrake with a cord. Landscape — crop for portrait. Bateman d. 1922 → PD.")
wel("bonelli-mandrake","V0042709EL","mf3gc266","rkntky9d",series="Giorgio Bonelli, Hortus Romanus (Rome, 1772–93), etchings by Magdalena Bouchard",title="Mandrake: flowering plant with fruit, seed and sectioned fruit",
    plant="mandrake",latin="Mandragora officinarum",signs=["scorpio","capricorn"],artist="Magdalena Bouchard (etcher) / Giorgio Bonelli",date="1772–93",medium="hand-coloured engraving",line_art=True,colour=True,tier="GR",
    notes="Clean coloured botanical etching of mandrake; single plant, portrait — a sober counterpart to the human-figure mandrakes.")
wel("ortus-children-plant","L0029212","urwb5rqz","wsewd47j",series="Ortus sanitatis (16th-c. edition; Wellcome dates woodcut 1547 group)",title="A plant with two children growing out of the buds",
    plant="fantastical plant bearing infants",latin="(legendary)",signs=["cancer","gemini"],artist="Anonymous",date="1547 (per related Wellcome woodcuts)",medium="hand-coloured woodcut",line_art=True,colour=True,tier="SR",
    notes="Green branching plant with two baby heads in its buds — utterly strange. Twins → Gemini; birth/mothers → Cancer. Date approximate.")
wel("famine-herbal-lotus","L0039408","hcckrf79","w83cj4ut",series="Jiuhuang bencao (Famine Relief Herbal), Ming edition 1593",title="Famine Relief Herbal (1593): Lotus root",
    plant="lotus",latin="Nelumbo nucifera",signs=["pisces","cancer"],artist="Anonymous (after Zhu Su's 1406 herbal)",date="1593",medium="woodblock print",line_art=True,colour=False,tier="UR",
    notes="Chinese woodblock lotus rising from water lines, with roots — clean line art, unusual for a Western set.")
wel("famine-herbal-thistle","L0034703","hgq5q33r","dtaep96v",series="Jiuhuang bencao (Famine Relief Herbal), Ming",title="Ciji cai (edible field thistle), Chinese woodcut",
    plant="field thistle",latin="Cirsium setosum",signs=["aries"],artist="Anonymous",date="Ming dynasty (16th c.)",medium="woodblock print",line_art=True,colour=False,tier="MR",
    notes="Thistle with Chinese text column — strong line art.")
wel("nature-print-three-ferns","V0043927","ccfgcanx","h3y4esar",series="Chromolithograph after a nature print (19th c.)",title="Three fern fronds",plant="ferns",latin="Filicopsida",signs=["gemini"],
    artist="Unknown",date="19th century",medium="nature print",line_art=False,colour=True,tier="UR",notes="Three green fronds side by side on white — clean.")
for slug,iiif,work,imgid,title,plant,lat,signs,tier,note in [
 ("bradbury-celandine","V0043920","vq43zxhc","dsewtnyn","Greater celandine (Chelidonium majus)","greater celandine","Chelidonium majus",["leo"],"UR","Culpeper: celandine 'an herb of the Sun, and under the celestial Lion'. Landscape-ish."),
 ("bradbury-dogs-mercury","V0043924","qfxxz7q2","efn3w3zf","Dog's mercury (Mercurialis perennis)","dog's mercury","Mercurialis perennis",["gemini","virgo"],"UR","'Mercury' plant for the Mercury signs; with roots; portrait."),
 ("bradbury-guelder-rose","V0043916","z89yjwhr","q7dr7ws9","Guelder rose (Viburnum opulus)","guelder rose","Viburnum opulus",["libra","taurus"],"MR","Sparse flowering stem."),
]:
    wel(slug,iiif,work,imgid,series="Henry Bradbury, colour nature prints (1850s)",title=title,plant=plant,latin=lat,signs=signs,artist="Henry Bradbury; Bradbury and Evans",date="1850s",
        medium="nature print",line_art=False,colour=True,tier=tier,notes=note)
wel("culpeper-zodiac-woman","L0016673","wfdnxtf4","rfaa95xe",series="Culpeper's English Physician and Complete Herbal (ed. Ebenezer Sibly, London, c.1790s), frontispiece plates",
    title="Celestial influence on the body of a woman (zodiac figure)",plant="(astrological plate)",latin="",signs=["aries","taurus","gemini","cancer","leo","virgo","libra","scorpio","sagittarius","capricorn","aquarius","pisces"],
    artist="Unknown engraver for Sibly's Culpeper",date="c. 1790s",medium="etching",line_art=True,colour=False,tier="SR",
    notes="Nude female figure in an oval ring of the twelve zodiac signs with rays to body parts — Culpeper's astrological medicine made visual. Ideal for a set header/card back/secret rare. Exact date per Wellcome record.")
wel("culpeper-zodiac-man","L0016672","wfdnxtf4","t373hkm7",series="Culpeper's English Physician and Complete Herbal (ed. Ebenezer Sibly, London, c.1790s), frontispiece plates",
    title="Celestial influence on the body of a man (zodiac figure)",plant="(astrological plate)",latin="",signs=["aries","taurus","gemini","cancer","leo","virgo","libra","scorpio","sagittarius","capricorn","aquarius","pisces"],
    artist="Unknown engraver for Sibly's Culpeper",date="c. 1790s",medium="etching",line_art=True,colour=False,tier="SR",notes="Male companion to the zodiac woman.")
wel("ortus-coral","L0048109","zuph7pum","b35hkbn4",series="Ortus sanitatis (Mainz: Meydenbach, 1491)",title="Corallus (coral) — Ortus sanitatis, De lapidibus",plant="coral (treated as a sea-plant)",latin="Corallium rubrum",
    signs=["pisces"],artist="Anonymous",date="1491",medium="hand-coloured woodcut",line_art=True,colour=True,tier="UR",notes="Orange coral 'tree' plus a small figure; open-book photo — crop. Medieval belief that coral was a sea plant that hardens in air.")
wel("robert-carnation-hollyhock","V0044157EL","js87pq9d","d6fuabgu",series="Nicolas Robert, flower etchings (Paris, c. 1660s)",title="A carnation (Dianthus caryophyllus) and hollyhock (Alcea rosea)",
    plant="carnation & hollyhock",latin="Dianthus caryophyllus; Alcea rosea",signs=["sagittarius"],artist="Nicolas Robert (1614–1685)",date="c. 1660s",medium="etching",line_art=True,colour=False,tier="GR",
    notes="Finest crisp etched line in the set — big ruffled carnation; excellent foil. Carnation = Sagittarius.")
wel("pink-outline-and-shaded","V0044176","h9vk4j89","ssv36gmj",series="Drawing-book etching (c. 1787)",title="A pink (Dianthus): two flowering stems, one in outline only",
    plant="pink / carnation",latin="Dianthus sp.",signs=["sagittarius"],artist="Unknown etcher",date="c. 1787",medium="etching",line_art=True,colour=False,tier="MR",
    notes="Same flower twice in ovals: pure outline and fully shaded — literally a foil layer and a print layer side by side. Landscape, crop each oval.")
wel("striped-carnation-watercolour","V0043463ER","z6zr9wrr","nur863qa",series="Wellcome botanical watercolours (unattributed)",title="Striped red carnation (Dianthus): flowering stem",
    plant="carnation",latin="Dianthus caryophyllus",signs=["sagittarius"],artist="Unknown",date="18th–19th century (undated in record)",medium="watercolour",line_art=False,colour=True,tier="GR",
    notes="Single centred carnation, white ground — clean card art. Artist/date not recorded by Wellcome (PDM).")

# Haeckel via archive.org (Wikimedia rate-limited during build): override 4 plates
HKL="Public domain. The BHL considers that this work is no longer under copyright protection. (archive.org, University of Illinois copy)"
_hk={"haeckel-orchidae":"n366","haeckel-nepenthaceae":"n310","haeckel-florideae":"n322","haeckel-filicinae":"n456"}
for e in ENTRIES:
    k=e["id"][7:]
    if k in _hk:
        n=_hk[k]
        e["src"]=f"https://archive.org/download/kunstformenderna00haec/page/{n}_w1400.jpg"
        e["institution"]="Internet Archive / Biodiversity Heritage Library"; e["licence"]=HKL
        e["page_url"]=f"https://archive.org/details/kunstformenderna00haec/page/{n}/mode/1up"
        e["series"]=HK+" — archive.org scan kunstformenderna00haec"
ENTRIES[:]=[e for e in ENTRIES if e["id"]!="herbal-haeckel-filicinae-2"]

# Fuchs 1542 uncoloured pages: source directly from the Smithsonian Libraries copy on archive.org (same BHL scan as the Commons/Flickr pages)
import re as _re, os as _os
for e in ENTRIES:
    m=_re.match(r"File:De historia stirpium commentarii insignes \(Page (\d+)\)",e["src"])
    if m:
        p=m.group(1)
        e["src"]=f"https://archive.org/download/Dehistoriastirp00Fuch/page/{p}_w1400.jpg"
        e["institution"]="Internet Archive / Biodiversity Heritage Library (Smithsonian Libraries copy)"
        e["licence"]="Public domain. The BHL considers that this work is no longer under copyright protection. (archive.org)"
        e["page_url"]=f"https://archive.org/details/Dehistoriastirp00Fuch/page/{p}/mode/1up"

# Kniphof via archive.org (Missouri/BHL scans of the 1757-64 3rd edition)
KNL="Public domain. The BHL considers that this work is no longer under copyright protection. (archive.org)"
def kn(id,ident,n,**kw):
    E(id,f"https://archive.org/download/{ident}/page/{n}_w1400.jpg",series=KN,artist="Johann Hieronymus Kniphof (with printer J. G. Trampe)",medium="nature print",line_art=True,colour=True,
      institution="Internet Archive / Biodiversity Heritage Library",licence=KNL,page_url=f"https://archive.org/details/{ident}/page/{n}/mode/1up",**kw)
ENTRIES[:]=[e for e in ENTRIES if e["id"] not in ("herbal-kniphof-passionflower-title","herbal-kniphof-title-vol10")]
kn("kniphof-passionflower-title","diohieronknipho2knip","n0",title="Title page, Centuria II, with passion flower and red flowers",plant="passion flower",latin="Passiflora caerulea",signs=["aquarius"],date="1758",tier="SR",
   notes="Blue nature-printed passion flower crowning the title, red blooms below, grass-stem frame. Passion flower = Aquarius.")
kn("kniphof-title-vol10","diohieronknipho10knip","n0",title="Title page, Centuria X, with red flower and star-shaped blooms",plant="mixed flowers",latin="various",signs=["aquarius","scorpio"],date="1763",tier="UR",notes="Title page framed by nature prints.")
kn("kniphof-title-sunflower","diohieronknipho3knip","n0",title="Title page, Centuria III, with passion flower, sunflower and foxglove-like spikes",plant="sunflower & passion flower",latin="Helianthus annuus; Passiflora",signs=["leo","aquarius"],date="1758",tier="SR",
   notes="Sunflower (yellow, bottom) + passion flower (top) framing the title — Leo's sunflower in a nature print.")
kn("kniphof-adonis","diohieronknipho2knip","n7",title="Adonis (pheasant's eye)",plant="yellow pheasant's eye",latin="Adonis vernalis",signs=["leo","aries"],date="1758",tier="GR",
   notes="Single plant, bright yellow flower, feathery leaves; foxing visible. Adonis — myth of the youth slain by Mars' boar.")

# Gerard prints from Library of Congress directly
for e in ENTRIES:
    if e["id"]=="herbal-gerard-goose-tree":
        e.update(src="https://tile.loc.gov/storage-services/service/pnp/ppmsca/16300/16381v.jpg",institution="Library of Congress, Prints & Photographs",
                 licence="No known restrictions on publication. (Library of Congress)",page_url="https://www.loc.gov/pictures/item/2007686381/")
    if e["id"]=="herbal-gerard-corn":
        e.update(src="https://cdn.loc.gov/master/pnp/cph/3b00000/3b08000/3b08200/3b08207u.tif",institution="Library of Congress, Prints & Photographs",
                 licence="No known restrictions on publication. (Library of Congress)",page_url="https://www.loc.gov/pictures/item/2005680893/")
