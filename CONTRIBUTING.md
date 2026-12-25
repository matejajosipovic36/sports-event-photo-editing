# Contributing / Doprinos

[Srpski](#srpski) · [English](#english)

## Srpski

Svako može da predloži izmenu. Predlog ne menja ništa dok ga vlasnik projekta ne pregleda i prihvati.

### Šta najviše pomaže

- Iskustvo sa drugim sportom ili događajem: šta je bitno i kako se kadrira.
- Podešavanja koja su radila u nekoj sali, uz kratak opis svetla, aparata i ISO vrednosti.
- Isprobano na Windowsu, na drugom aparatu ili u novijoj verziji Lightrooma: šta radi, a šta ne.
- Greške u skriptama i nejasna uputstva.

### Kako

**Bez programiranja:** otvori karticu **Issues**, pritisni **New issue**, izaberi grešku ili
predlog i popuni kratak obrazac. Može na srpskom ili engleskom.

**Izmena fajla:** otvori fajl na GitHubu, pritisni olovku, izmeni ga, pa **Propose changes** i
**Create pull request**. GitHub sam pravi tvoju kopiju. Jedan predlog neka menja jednu stvar.

### Pre slanja: privatnost

Sve što pošalješ je javno i ostaje u istoriji i kad se kasnije obriše. Zato nemoj da šalješ:

- **tuđe slike** ni slike na kojima se vide ljudi, naročito deca. Problem opiši rečima ili brojevima.
- imena ljudi, timova i klijenata, mejlove, brojeve telefona i linkove do foldera sa slikama
- putanje sa svog računara (često sadrže tvoje ime), Lightroom kataloge i `.xmp` fajlove
- lozinke i ključeve

Tvoje korisničko ime i mejl iz podešavanja za Git vide se uz izmenu. Ako nećeš da se vidi mejl,
uključi „Keep my email addresses private“ u podešavanjima GitHuba.

### Pravila za sadržaj

- Uputstva za Claude i skripte su na engleskom. README i ovaj fajl su na oba jezika.
- Objasni zašto pravilo postoji. Razlikuj ono što si isprobao od onoga što misliš.
- Originalne slike se nikada ne menjaju i ne brišu. Predlog koji to menja neće biti prihvaćen.
- Skripte koriste samo Python 3.9+ i Pillow, i ništa ne šalju na internet.
- Ne menjaj `download/`. Taj paket se pravi ponovo posle prihvatanja (`python3 tools/build_zip.py`).

Slanjem se slažeš da tvoj doprinos bude pod istom licencom, [MIT No Attribution](LICENSE).

---

## English

Anyone can suggest a change. A suggestion changes nothing until the project's owner has reviewed and
accepted it.

### What helps most

- Experience with another sport or event: what matters and how to frame it.
- Settings that worked in a hall, with a short note on the light, camera and ISO.
- Results from Windows, another camera or a newer Lightroom version: what works and what does not.
- Bugs in the scripts and unclear instructions.

### How

**Without programming:** open the **Issues** tab, press **New issue**, choose problem or suggestion,
and fill in the short form, in English or Serbian.

**Changing a file:** open the file on GitHub, press the pencil, edit it, then **Propose changes** and
**Create pull request**. GitHub makes your copy for you. Please change one thing per suggestion.

### Before you send: privacy

Everything you send is public and stays in the history even if it is deleted later. So do not send:

- **other people's photos** or photos that show people, especially children. Use words or numbers.
- names of people, teams and clients, email addresses, phone numbers, links to photo folders
- paths from your computer (they often contain your name), Lightroom catalogs and `.xmp` files
- passwords and keys

Your user name and the email in your Git settings are visible with a change. To hide the email, turn
on "Keep my email addresses private" in the GitHub settings.

### Rules for the content

- Instructions for Claude and the scripts are in English. The README and this file are in both languages.
- Explain why a rule exists. Keep what you have tested apart from what you believe.
- Original photos are never changed or deleted. A suggestion that breaks this is not accepted.
- Scripts use only Python 3.9+ and Pillow, and send nothing to the internet.
- Leave `download/` alone. The package is rebuilt after merging (`python3 tools/build_zip.py`).

By contributing you agree that your contribution is under the same license,
[MIT No Attribution](LICENSE).
