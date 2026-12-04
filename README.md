# HxBase — modern xBase (Clipper/dBaseIII ihletés)

Tisztán szöveges konzol (80×25-ös rács, ANSI) + SQLite + p-kód + exe-build. Nincs OOP, nincs GUI, csak a régi egyszerű nyelv modern elemekkel.

## Gyors indítás

```bat
cd hxbase
python -m hxbase run examples\hello.prg
python -m hxbase run examples\vevok.prg --headless
```

Parancsok:

| parancs | mit csinál |
|---|---|
| `python -m hxbase run app.prg [--headless]` | `.prg` futtatása szöveges konzolon (vagy headless, kimenet-csövezéshez) |
| `python -m hxbase run app.prg --gui [--grid 130x32]` | GUIClipper: ugyanez a `.prg` rendes natív GUI-n (felirat/beviteli mező/jelölődoboz/lenyíló lista/gomb, bal oldali menü, Treeview BROWSE). Rács: `80x25`, `130x32`, `155x48` |
| `python -m hxbase compile app.prg -o app.pcode` | fordítás hordozható p-kódra (JSON) |
| `python -m hxbase runpcode app.pcode [--headless]` | p-kód futtatása (a futtató önmagában) |
| `python -m hxbase build app.prg -o dist\app.exe [--windowed]` | p-kód + runtime beágyazása → önálló `.exe` (PyInstallerrel, fallback: hordozható mappa); `--windowed` = terminál ablak nélküli GUI exe |
| `build.bat forras.prg [kimenet.exe]` | ugyanez egy paranccsal, pl. `build.bat examples\teszt50.prg` → `dist\teszt50.exe` |
| `python -m hxbase ide [fajl.prg]` | HxBase IDE: szerkesztő + F1 súgó + Ctrl+Space kiegészítés + kódkönyvtár + Futtatás(F9)/Build |

Az exe hordozható: a `.db` fájlokat az exe mellé (vagy a `HXBASE_DIR` mappába) teszi, nincs szükség telepített Pythonra. Fejlesztéshez `run`, terjesztéshez `build`.

## GUIClipper

Ugyanaz a nyelv és VM, rendes natív GUI-frontenddel (`hxbase/guiscreen.py`) — konzolrács nélkül. A `.prg`-k változtatás nélkül futnak, a `@ sor,oszlop` koordináták adják a világos form elrendezését:

- rácsok: `80x25` (eredeti), `130x32` (kiterjesztett), `155x48` (extrém) — `--grid` kapcsolóval vagy `HXBASE_GRID` környezeti változóval,
- `READ` = valódi űrlap a koordinátákon (beviteli mező, jelölődoboz, **lenyíló lista**, akciógombok + OK/Megse), `MENU` = bal oldali lista, `MSGBOX`/`WAIT`/`ACCEPT`/`INPUT` = keretbe ágyazott dialógus, `BROWSE` = görgethető táblázat (Treeview) `[+]` sor-részletezővel,
- az exe GUI-első: induláskor GUI-t próbál (`--headless` / `HXBASE_HEADLESS=1` kényszerít konzolt, `--console` / `HXBASE_GUI=0` tiltja a GUI-t), kijelző nélkül automatikusan konzolra esik vissza.

```bat
python -m hxbase run examples\widgets.prg --gui --grid 130x32
build.bat examples\szamla\szamla.prg
dist\szamla.exe --grid 155x48
```

## HxBase IDE

`python -m hxbase ide [fajl.prg]` — teljes értékű szerkesztő (nincs szükség betűformázásra):

- megnyitás/mentés, visszavonás, **keresés/csere**, ugrás a szöveg elejére/végére, kijelölés-kezelés, Tab/Shift+Tab behúzás, sorszámos margó, állapotsor (sor/oszlop),
- **F1**: tartalomfüggő magyar súgó a kurzor alatti parancsról + parancslista böngésző,
- **Ctrl+Space**: Lazarus-szerű parancskiegészítés (gépelésre szűkülő lista),
- **kódkönyvtár** (`hxbase_library.json`): kijelölés mentése kódrészletként, beszúrás listából előnézettel, törlés; 12 beépített mintával indul,
- **F9**: mentés + futtatás GUI-ban (külön folyamatban), Build menü (konzolos / ablak nélküli exe) naplózott kimenettel.

## Számlázó mintaalkalmazás

`examples/szamla/szamla.prg` — komplett rendszer a nyelvben írva:

- automatikus sorszám (`yxas-YYYY/nnnnnn` számla/storno, `SZ-YYYY/nnnnnn` szállító, `Vnnnnn` vevő, `Cnnnnn` cikk — minden új kód automatikus, semmit sem kell fejben tartani; választáskor `?`-re listából lehet pickelni),
- vevők, cikkek, cégadatok, súlyozott átlagáras raktár (bevét: `új átlagár = (régi készlet×régi ár + bevételezett×ár) / új készlet`),
- szállítólevél készítés készletfogyással, számla a szállítóból (dupla számlázás védelemmel), storno negatív tételekkel + készlet-visszatétellel (dupla storno védelemmel),
- magyar kötelező tartalom (eladó/vevő+adószám, kelt/telj/fizhat, fizetési mód, tételenkénti áfa, összesítők), `PDFSTART/PDFSOR/.../PDFMENT`-tel PDF-be nyomtatható,
- minden ablak más, visszafogott témaszínnel (`SET THEME TO KEK|ZOLD|BARNA|BORDO|SZURKE|ALAP`).

```bat
python -m hxbase run examples\szamla\szamla.prg
build.bat examples\szamla\szamla.prg
```

## Nyelv (MVP, lásd SPEC.md)

- `@ sor,oszlop SAY kif [COLOR "W/B"]`, `@ sor,oszlop GET valto`, `READ`, `CLEAR`, `?`, `??`
- `IF/ELSEIF/ELSE/ENDIF`, `DO WHILE/ENDDO`, `FOR/NEXT`, `DO CASE/CASE/OTHERWISE/ENDCASE`, `EXIT/LOOP`
- `FUNCTION/PROCEDURE ... RETURN`, `DO nev()`, `TRY/CATCH/ENDTRY`
- DBF-szemantika SQLite felett: `CREATE tab (nev C(30), kor N(3), szul D, aktiv L)`, `USE`, `SELECT`, `APPEND BLANK`, `REPLACE mezo WITH kif`, `SKIP`, `GO TOP/BOTTOM/n`, `SEEK`, `LOCATE FOR/CONTINUE`, `DELETE/RECALL/PACK/ZAP`, `LIST`, `BROWSE`, `INDEX ON mezo TO tag`, `SQL "..."`
- Modern: `JSONSTRING()`, `JSONPARSE()`, `HTTPGET(url)`, `FILE()`, UTF-8, `.db` fájlok
- Szöveges konzol: 80x25-ös rács ANSI-val (`MENU "a,b,c" TO v TITLE "t"`, `MSGBOX()` keretes ablakként a rácson)

## Exe-modell

1. `compile`: `.prg` → `.pcode` (AST-JSON, 1. verzió).
2. `build`: stub VM + beágyazott p-kód → PyInstaller `--onefile` → `app.exe`. Telepítés nélkül fut, az SQLite statikusan a csomagban van.

## Követelmény

Csak Python 3.10+ (sqlite3 a stdlibben, külső függőség nincs). Exe-hez: `pip install pyinstaller`.
