"""HxBase magyar parancssugo (F1): parancs -> (szintaxis, leiras, pelda)."""

COMMANDS = {
"CLEAR": ("CLEAR [SCREEN]",
    "Kepernyo torlese.",
    "CLEAR"),
"@": ("@ sor,oszlop SAY kif [COLOR c] | @ sor,oszlop GET valtozo [PICTURE p]",
    "Kiperes adott poziciora (SAY) vagy beviteli mezo (GET).",
    '@ 5,10 SAY "Nev:"\n@ 5,16 GET m_nev\nREAD'),
"CHECKBOX": ("@ sor,oszlop CHECKBOX valtozo [PROMPT szoveg]",
    "Logikai jelolonegyzet (.T./.F.).",
    '@ 6,10 CHECKBOX m_hir PROMPT "Hirlevel"'),
"RADIO": ('@ sor,oszlop RADIO valtozo OPTIONS "a,b,c" [TITLE t]',
    "Egyvalasztos legordulo lista (1-tol sorszamozva).",
    '@ 7,10 RADIO m_fiz OPTIONS "KP,Bankkartya" TITLE "Fizetes"'),
"BUTTON": ('@ sor,oszlop BUTTON "felirat" ACTION fuggveny()',
    "Kattinthato gomb; Enter/click futtatja a fuggvenyt.",
    '@ 8,10 BUTTON "Rendben" ACTION kesz()'),
"READ": ("READ",
    "Beviteli mezok aktivizalasa: TAB vegigsetal, Enter tovabb/OK, Ctrl+W kesz, Esc megse.",
    "READ"),
"?": ("? kif [, ...]",
    "Sor kiirasa a kepernyore/listaba.",
    '? "Osszeg: " + STR(m_ossz)'),
"MENU": ('MENU "a,b,c" TO valtozo [TITLE cim]',
    "Valasztomenu; a valtozo a kivalasztott sorszamot kapja (0 = megse).",
    'MENU "Uj,Lista,Vege" TO m_m TITLE "Fomenu"'),
"IF": ("IF feltetel ... [ELSEIF ...] [ELSE ...] ENDIF",
    "Elagazas.",
    "IF m_kor >= 18\n  ? \"Felnott\"\nELSE\n  ? \"Kiskoru\"\nENDIF"),
"DOWHILE": ("DO WHILE feltetel ... ENDDO",
    "Eloltesztelo ciklus. EXIT kilep, LOOP ugrik.",
    "GO TOP\nDO WHILE .NOT. EOF()\n  ? NEV\n  SKIP\nENDDO"),
"FOR": ("FOR valtozo = tol TO ig [STEP lepes] ... NEXT",
    "Szamlalo ciklus.",
    "FOR i = 1 TO 10\n  ? STR(i)\nNEXT"),
"DOCASE": ("DO CASE / CASE feltetel ... [OTHERWISE ...] ENDCASE",
    "Tobbagu elagazas.",
    "DO CASE\nCASE m_m = 1\n  DO uj()\nOTHERWISE\n  ? \"?\"\nENDCASE"),
"FUNCTION": ("FUNCTION nev([arg, ...]) ... RETURN [kif]",
    "Fuggveny definicio (PROCEDURE ugyanaz). DO nev() hivja.",
    "FUNCTION duplaz(m_x)\nRETURN m_x * 2"),
"TRY": ("TRY ... CATCH ... ENDTRY",
    "Hibakezeles; a hiba szovege az ERROR memvaltozoba kerul.",
    "TRY\n  USE regi\nCATCH\n  ? ERROR\nENDTRY"),
"USE": ("USE tabla [ALIAS a] | USE",
    "Tabla megnyitasa (SQLite .db) vagy zarasa.",
    "USE vevo"),
"SELECT": ("SELECT n | alias",
    "Aktualis munkaterulet valtasa.",
    "SELECT vevo"),
"CLOSE": ("CLOSE [ALL | DATABASE]",
    "Terulet zarasa; ALL az osszeset.",
    "CLOSE ALL"),
"CREATE": ("CREATE [TABLE] nev (mezo TIPUS[(h[,t])], ...)",
    "Tabla letrehozasa. Tipusok: C(n) D L M N(sz,t).",
    "CREATE vevo (kod C(10), nev C(40), kor N(3))"),
"APPEND": ("APPEND BLANK",
    "Uj ures rekord.",
    "APPEND BLANK"),
"REPLACE": ("REPLACE mezo WITH kif [, ...]",
    "Aktualis rekord mezoinak irasa.",
    "REPLACE nev WITH m_nev, kor WITH 30"),
"SKIP": ("SKIP [n]",
    "Rekordmutato leptetese (negativ is).",
    "SKIP"),
"GO": ("GO TOP | GO BOTTOM | GO[N] n | GOTO n",
    "Pozicionalas: elso/utolso/sorszamu rekord.",
    "GO TOP"),
"SEEK": ("SEEK kif",
    "Kereses az elso mezoben (eleje-egyezes is).",
    "SEEK m_kod"),
"LOCATE": ("LOCATE FOR feltetel",
    "Felteteles kereses elolrol.",
    "LOCATE FOR kor > 30"),
"CONTINUE": ("CONTINUE",
    "Kereses folytatasa a kovetkezo talalatig.",
    "CONTINUE"),
"DELETE": ("DELETE [FOR feltetel]",
    "Torlesre jeloles (PACK veglegesit).",
    "DELETE FOR kor < 18"),
"RECALL": ("RECALL", "Torlesjel visszavonasa.", "RECALL"),
"PACK": ("PACK", "Torolt rekordok fizikai eltavolitasa.", "PACK"),
"ZAP": ("ZAP", "Tabla teljes uritese.", "ZAP"),
"LIST": ("LIST [FOR feltetel]", "Igazitott tablazatos lista.", "LIST FOR kor > 18"),
"BROWSE": ("BROWSE", "Gorheto tablazat.", "BROWSE"),
"INDEX": ("INDEX ON mezo TO tag", "Fizikai index letrehozasa.", "INDEX ON kod TO kodix"),
"SORT": ("SORT TO ujtab ON mezo [/D] [FOR felt]",
    "Rendezett masolat keszitese (/D = csokkeno).",
    "SORT TO rendezett ON nev"),
"SUM": ("SUM kif TO valtozo [FOR felt]", "Osszegzes.", "SUM netto TO m_n FOR ev = 2026"),
"AVERAGE": ("AVERAGE kif TO valtozo [FOR felt]", "Atlag.", "AVERAGE kor TO m_a"),
"COUNT": ("COUNT TO valtozo [FOR felt]", "Darabszam.", "COUNT TO m_db FOR aktiv"),
"COPY": ("COPY TO fajl DELIMITED", "Tabla mentese CSV-be.", "COPY TO ment DELIMITED"),
"APPENDFROM": ("APPEND FROM fajl [DELIMITED]", "CSV beolvasasa a tablaba.", "APPEND FROM ment.csv DELIMITED"),
"SQL": ('SQL "lekerdezes"', "Direkt SQL az aktualis adatbazison.", 'SQL "SELECT * FROM vevo"'),
"SET": ('SET beallitas | SET FILTER TO felt | SET DELETED ON|OFF | SET THEME TO nev | SET TITLE TO cim',
    "Mukodesi kapcsok: szuro, torolt-lathatosag, ablaktema, fejlec cim.",
    'SET THEME TO KEK'),
"WAIT": ("WAIT [uzenet]", "Varakozas billentyure.", "WAIT"),
"ACCEPT": ('ACCEPT [TO valtozo] [PROMPT szoveg]', "Szoveges bekeres.", 'ACCEPT TO m_nev PROMPT "Nev:"'),
"INPUT": ('INPUT [TO valtozo] [PROMPT szoveg]', "Szam/szoveg bekeres.", 'INPUT TO m_kor PROMPT "Kor:"'),
"MSGBOX": ("MSGBOX(kif [, cim])", "Uzenetablak.", 'MSGBOX("Kesz!", "Info")'),
"DO": ("DO nev([arg, ...])", "Fuggveny/eljaras hivasa.", "DO fomenu()"),
"EXIT": ("EXIT", "Kilepes a ciklusbol.", "EXIT"),
"LOOP": ("LOOP", "Ugras a ciklus elejere.", "LOOP"),
"RETURN": ("RETURN [kif]", "Visszateres fuggvenybol (ertekkel is).", "RETURN m_ossz"),
"QUIT": ("QUIT | CANCEL", "Program vege.", "QUIT"),
"STORE": ("STORE kif TO v1 [, v2, ...]", "Ertekadas tobb valtozonak.", "STORE 0 TO m_a, m_b"),
"UPPER": ("UPPER(s)", "Nagybetusit.", 'UPPER("abc")'),
"LOWER": ("LOWER(s)", "Kisbetusit.", 'LOWER("ABC")'),
"ALLTRIM": ("ALLTRIM(s) | LTRIM(s) | RTRIM(s)", "Szokozok levagasa.", 'ALLTRIM("  a ")'),
"LEN": ("LEN(s)", "Hossz.", 'LEN("abc")'),
"SUBSTR": ("SUBSTR(s, tol [, db])", "Reszszoveg (1-tol).", 'SUBSTR("abcdef", 2, 3)'),
"LEFT": ("LEFT(s, n) | RIGHT(s, n)", "Bal/jobb n karakter.", 'LEFT("abcdef", 2)'),
"AT": ("AT(mit, miben)", "Pozicio (1-tol, 0 = nincs).", 'AT("n", "anna")'),
"RAT": ("RAT(mit, miben)", "Utolso elofordulas.", 'RAT("n", "anna")'),
"STR": ("STR(sz [, hossz [, tizedes]])", "Szam -> szoveg.", 'STR(123.4, 8, 2)'),
"VAL": ("VAL(s)", "Szoveg -> szam.", 'VAL("12")'),
"CHR": ("CHR(kod) | ASC(kar)", "Karakterkod oda-vissza.", "CHR(65)"),
"DATE": ("DATE() | TIME()", "Mai datum / ido (ISO).", "DATE()"),
"YEAR": ("YEAR(d) | MONTH(d) | DAY(d)", "Datumreszek.", "YEAR(DATE())"),
"DTOC": ("DTOC(d) | CTOD(s) | DTOS(d) | DADD(d, nap)",
    "Datumkonverziok; DADD napot ad hozza.",
    'DADD(DATE(), 8)'),
"IIF": ("IIF(feltetel, igen, nem)", "Felteteles ertek.", 'IIF(m_kor>18, "F", "K")'),
"EMPTY": ("EMPTY(kif)", "Ures-e (\"\", 0, .F., NIL).", "EMPTY(m_nev)"),
"INT": ("INT(sz) | ROUND(sz [, t]) | ABS(sz) | MIN(..) | MAX(..)", "Szamfuggvenyek.", "ROUND(2.5)"),
"TRANSFORM": ('TRANSFORM(ertek, kep)', 'Formazott szoveg: "999,999.99", "$".', 'TRANSFORM(1234.5, "999,999.99")'),
"HFMT": ("HFMT(ertek [, tizedes])", "Magyar penzformatum: ezres szokoz, vesszo.", "HFMT(1234567.8)"),
"REPLICATE": ('REPLICATE(s, n) | SPACE(n)', "Ismetles / szokozok.", 'REPLICATE("*", 5)'),
"PADL": ('PADL(s, h [, kit]) | PADR | PADC', "Balra/jobbra/kozepre igazitas.", 'PADL("12", 5, "0")'),
"STUFF": ("STUFF(s, tol, torol, beszur)", "Szovegcsere pozicio szerint.", 'STUFF("abcdef", 2, 3, "XY")'),
"STRTRAN": ("STRTRAN(s, keres, csere)", "Szovegcsere.", 'STRTRAN("a-b", "-", "/")'),
"VALTYPE": ("VALTYPE(kif)", "Tipusjel: C N D L U A H.", "VALTYPE(m_x)"),
"EOF": ("EOF() | BOF()", "Tabla vege/eleje.", "DO WHILE .NOT. EOF()"),
"RECNO": ("RECNO() | RECCOUNT()", "Rekord sorszam / darab.", "RECCOUNT()"),
"DELETED": ("DELETED()", "Torlesre jelolt-e.", "DELETED()"),
"FCOUNT": ("FCOUNT() | FIELDNAME(n)", "Mezok szama / n-edik neve.", "FIELDNAME(1)"),
"DBFNAME": ("DBFNAME() | ALIAS()", "Adatbazisfajl / alias neve.", "ALIAS()"),
"FILE": ("FILE(nev)", "Fajl letezik-e.", 'FILE("vevo.db")'),
"INKEY": ("INKEY()", "Billentyukod (MVP: 0).", "INKEY()"),
"JSONSTRING": ("JSONSTRING(ertek) | JSONPARSE(s)", "JSON kodolas/dekodolas.", 'JSONPARSE(\'{"a":1}\')'),
"HTTPGET": ("HTTPGET(url)", "Web lekeres szovegkent.", 'HTTPGET("https://pelda.hu")'),
"PDFSTART": ("PDFSTART(fajl) ... PDFMENT()", "PDF dokumentum nyitasa/mentese.", 'PDFSTART("sz.pdf")'),
"PDFCIM": ('PDFCIM(sor) | PDFFEJL(sor) | PDFSOR(sor)', "Cim / fejezet / sorszoveg a PDF-be.", 'PDFCIM("SZAMLA")'),
"PDFVONAL": ("PDFVONAL() | PDFOLDAL()", "Vizszintes vonal / oldaltores.", "PDFVONAL()"),
}


def get_help(word):
    """Sugo keresese: fuggvenynevet zarojel nelkul is elfogadja."""
    w = (word or "").strip().upper()
    if not w:
        return None
    if w in COMMANDS:
        return COMMANDS[w]
    base = w.rstrip("(").rstrip()
    if base in COMMANDS:
        return COMMANDS[base]
    if w == "ELSEIF" or w == "ELSE":
        return COMMANDS["IF"]
    if w in ("PROCEDURE",):
        return COMMANDS["FUNCTION"]
    if w in ("GOTO",):
        return COMMANDS["GO"]
    if w in ("ENDIF", "ENDDO", "NEXT", "ENDCASE", "OTHERWISE", "CASE", "ENDTRY", "CATCH"):
        return ("Vezerlesi zaroszavak",
            "Blokkot zar/nyit: a hozzatartozo nyito parancs sugojat lasd (IF, DO WHILE, FOR, DO CASE, TRY).",
            "")
    return None


def completion_words():
    words = set(COMMANDS.keys())
    words.update(["TO", "FOR", "WITH", "STEP", "ALIAS", "DELIMITED", "FIELDS",
                  "TITLE", "PROMPT", "PICTURE", "COLOR", "OTHERWISE", "ENDIF",
                  "ENDDO", "NEXT", "ENDCASE", "ENDTRY", "CATCH", "GOTO"])
    return sorted(words)


def complete_prefix(prefix):
    """Lazarus-szeru kiegeszites: prefixre illo szavak."""
    p = (prefix or "").upper()
    if not p:
        return []
    return [w for w in completion_words() if w.startswith(p)]
