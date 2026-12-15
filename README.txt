ZvejOK - bandomasis oficialaus teksto paemimas

1. GitHub saugykloje sukurkite scripts/fetch_legal.py is siame ZIP esancio fetch_legal.py.
2. Sukurkite .github/workflows/legal-fetch.yml is siame ZIP esancio legal-fetch.yml.
3. Actions -> ZvejOK oficialaus teksto paemimas (bandomasis) -> Run workflow.
4. Atsidarykite paleidima ir skiltyje Artifacts atsisiuskite legal-snapshot.
5. Perziurekite official-edition.txt, snapshot.json ir patikrinkite priedu pilnuma.

SVARBU:
- Naudojama konkreti oficiali 2026-05-14 suvestine redakcija, NE naujausios redakcijos automatine paieska.
- GitHub Actions artefaktai neirasomi i saugykla ir nekeicia rules-data.json.
- Kad butu galima lyginti skirtingus paleidimus, reikes nuolatinio ankstesnes redakcijos saugojimo.
- Tai tik saugus duomenu parsisiuntimo bandymas, ne automatine teisines informacijos publikavimo sistema.
- Jei atsisiuntimas ar tikrinimas nepavyksta, procesas baigiamas klaida.
