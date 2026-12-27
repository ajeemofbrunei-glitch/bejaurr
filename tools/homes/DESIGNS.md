# House designs in the housing schemes (data-roofs.js)

Roof colours: every house in Brunei's named housing areas (and the kampongs that hold the big schemes) gets the roof colour read from
Sentinel-2 pictures: the middle value of 10 to 14 cloud-free pictures from 2024 to 2026, over the building's outline (10 m pixels).
An estimate: small roofs mix with the yard around them. Made by tools/homes/s2_housing.py, then tools/homes/roofs_data.py.
Contains modified Copernicus Sentinel data 2024-2026. Checked by eye against satellite imagery in Panaga, Mengkubau and Lambak Kanan.

Styles, only where photos show the design:
1. Panaga 2000 Housing, semi-detached pairs (the 16 x 15 m outlines south of Jalan Tengah, Panaga): two storeys, cream walls,
   gable roof along the pair. Photos: bruneiresources.blogspot.com 2009-11 "BEDB's 2000 Housing Project" and 2010-10
   "BEDB Houses at Pandan, Kuala Belait" (sample houses: cream walls, dark brown panel, red metal gable roof, red porch roof).
2. Panaga 2000 Housing terrace rows (the long 56 x 16 m outlines there): two storeys, cream walls, gable roof along the row.
   Satellite imagery shows some precincts with white roofs, some with red; the roof colour comes from Sentinel-2.
3. RPN Panchor (Mengkubau): two-storey terraces and semi-detached, cream, pale yellow and peach walls, gable roofs
   (handover photos, bruneiresources.blogspot.com 2015-02 "HM Sultan Brunei presented 1,738 houses").
4. Lambak Kanan flats: six storeys (sources say six; one says seven), white walls; red hipped roofs on satellite imagery.

Not changed yet, for want of photos: walls of all other schemes; the 2008 "standard" and "deluxe" models (Rimba, Telisai);
the Lumut and Sungai Liang 2010 design (two storeys, one-way sloping roof, white); Bukit Beruang's cluster houses; Lugu.
Research notes and the full list: bejaurr-research-27-dec/out/perumahan/house_models_all.csv in the owner's research pack.
