# Sports and event photo editing: a skill for Claude

[Srpski](#srpski) · [English](#english)

---

## Srpski

Daš Claude-u folder sa stotinama ili hiljadama slika sa utakmice ili događaja, a on uradi ceo posao
u Lightroom Classicu: izabere slike, iseče ih i ispravi, ujednači boje i svetlo, skine šum, izveze i
proveri. Skill je nastao na pravim poslovima u mračnim salama. U njemu je i ono što prvi put nije
uspelo, da ti ne bi ponavljao iste greške.

Ne dobijaš iste slike kao mi, nego isti način rada. Claude te na početku pita šta voliš, prvo ti
pokaže desetak gotovih slika, pa tek onda radi ostale. Tvoj ukus pamti u fajlu, pa svaki sledeći
posao počinje od njega.

### Šta ti treba

- Računar sa **Lightroom Classicom** (ne samo „Lightroom“). Za Denoise pomaže bolja grafička kartica.
- **Claude**, najbolje aplikacija za računar, sa pristupom folderu sa slikama i dozvolom da upravlja
  ekranom. Bez toga i dalje radi, ali ti klikćeš po njegovim uputstvima.
- **Python 3.9 ili noviji** i Pillow. Ako ih nemaš, Claude će ti reći kako da ih instaliraš.
- Najmanje 15 GB slobodnog prostora, a za velike poslove više.

### Instalacija

**Najlakše:** otvori folder [`download`](download), preuzmi `sports-event-photo-editing.zip` i ne
raspakuj ga. Na claude.ai ili u aplikaciji otvori **Customize > Skills**, pritisni **+**, pa
**Create skill > Upload a skill** i izaberi taj fajl. Ako umesto toga vidiš **Plugins**, idi na
**Add > Upload plugin**. U podešavanjima mora da bude uključeno izvršavanje koda i pravljenje fajlova.

**Claude Code:** `/plugin install sports-event-photo-editing --marketplace VLASNIK/REPO`, gde je `VLASNIK/REPO` deo adrese
ove stranice posle `github.com/`

**Ručno:** kopiraj folder `plugins/sports-event-photo-editing/skills/sports-event-photo-editing` u
`~/.claude/skills/`.

### Kako se koristi

Napiši običnim rečima, na primer:

- „U ovom folderu je 900 slika sa rukometa. Bitni su plavi. Treba mi oko 120 slika do sutra.“
- „Izaberi najbolje slike sa koncerta, ali nemoj da ih obrađuješ.“
- „Boje mi se razlikuju od slike do slike. Ujednači ih.“
- „Imam mali limit, radi u štedljivom režimu.“

### Dobro je da znaš

- Originali se ne brišu, ne pomeraju i ne menjaju. Odbijene slike samo dobiju oznaku.
- Skripte upisuju podešavanja u `.xmp` fajlove pored slika i pre toga naprave kopiju.
- Slike gleda Claude, što znači da ih šalješ servisu. Ako slikaš decu ili privatne događaje, prvo
  proveri da li to smeš.
- Veliki poslovi troše dosta limita. Posao može da se podeli na više dana.
- Probaj prvo na malom folderu. Skill dolazi bez garancije.

### Podeli dalje

Skill je besplatan. Možeš da ga koristiš, menjaš i deliš, i ne moraš nikoga da navodiš. Ako si
zadovoljan ili zadovoljna rezultatom, bilo bi lepo da ga pošalješ još nekome kome bi koristio.

### Pomozi da bude bolji

Projekat je otvoren za svačije predloge: iskustvo sa drugim sportom, podešavanja iz tvoje sale, greške,
bolja objašnjenja. Kako se šalju piše u [CONTRIBUTING.md](CONTRIBUTING.md). Ne šalji tuđe slike ni
privatne podatke, jer je sve javno.

---

## English

Give Claude a folder with hundreds or thousands of photos from a match or an event, and it does the
whole job in Lightroom Classic: choosing, cropping, straightening, matching colour and light,
removing noise, exporting and checking. The skill grew out of real jobs in dim sports halls. It also
contains what went wrong the first time, so that you do not have to repeat it.

You get the way of working, not identical photos. Claude asks what you like, shows you about ten
finished photos first, and only then edits the rest. It keeps your taste in a file, and the next job
starts from there.

### What you need

- A computer with **Lightroom Classic** (not only "Lightroom"). A good graphics card helps Denoise.
- **Claude**, ideally the desktop app, with access to your photo folder and permission to control the
  screen. It works without that too, but then you do the clicking and Claude guides you.
- **Python 3.9 or newer** and Pillow. Claude tells you how to install them if they are missing.
- At least 15 GB of free disk space, more for big jobs.

### Installation

**Easiest:** open the [`download`](download) folder, download `sports-event-photo-editing.zip` and do
not unpack it. On claude.ai or in the app open **Customize > Skills**, press **+**, then **Create
skill > Upload a skill**, and choose the file. If you see **Plugins** instead, use **Add > Upload
plugin**. Code execution and file creation must be turned on in the settings.

**Claude Code:** `/plugin install sports-event-photo-editing --marketplace OWNER/REPO`, where `OWNER/REPO` is the part of
this page's address after `github.com/`

**By hand:** copy the folder `plugins/sports-event-photo-editing/skills/sports-event-photo-editing` to
`~/.claude/skills/`.

### How to use it

Say it in your own words, for example:

- "This folder has 900 photos from a handball match. The blue team matters. I need about 120 by tomorrow."
- "Pick the best photos from the concert, but do not edit them."
- "The colours differ from photo to photo. Make them match."
- "My usage limit is small, work in economy mode."

### Good to know

- Originals are not deleted, moved or changed. Rejected photos only get a flag.
- The scripts write settings to `.xmp` files next to the photos, and make a backup first.
- Claude looks at the photos, which means that they are sent to the service. Check that this is
  allowed if you photograph children or private events.
- Big jobs use a good part of a usage limit. The work can be spread over several days.
- Try a small folder first. The skill comes without warranty.

### Pass it on

The skill is free. Use it, change it and share it; you do not have to credit anyone. If you are happy
with the result, it would be nice to send it to someone else who could use it.

### Help make it better

Suggestions are welcome from everyone: experience with another sport, settings from your hall, bugs,
clearer explanations. [CONTRIBUTING.md](CONTRIBUTING.md) explains how. Do not send photos of other
people or private data, because everything is public.

---

Not affiliated with Adobe or Anthropic. Lightroom is a trademark of Adobe.
License: [MIT No Attribution](LICENSE).
