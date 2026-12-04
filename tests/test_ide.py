"""IDE segedfuggvenyek tesztje (kijelzo nelkul is fut)."""


def test_help_lookup():
    from hxbase.help_hu import get_help
    assert "IF" in get_help("IF")[0]
    assert get_help("endif") is not None
    assert "UPPER" in get_help("UPPER(")[0]
    assert get_help("xyz123") is None
    assert get_help("") is None


def test_completion():
    from hxbase.help_hu import complete_prefix, completion_words
    assert "USE" in complete_prefix("US")
    assert complete_prefix("ZZZTOP") == []
    assert len(completion_words()) > 60


def test_snippet_library(tmp_path):
    from hxbase.ide import load_library, save_library
    p = str(tmp_path / "lib.json")
    lib = load_library(p)
    assert "FOR ciklus" in lib  # alapertelmezett keszlet
    lib["Sajat"] = 'X = 1\n? X'
    save_library(lib, p)
    lib2 = load_library(p)
    assert lib2["Sajat"] == 'X = 1\n? X'


def test_complete_at_logic():
    from hxbase.ide import complete_at

    class FakeText:
        def __init__(self, before):
            self.before = before

        def index(self, what):
            return "1.0"

        def get(self, a, b):
            return self.before

    prefix, words = complete_at(FakeText("  @ 5,10 SAY X\n  US"))
    assert prefix == "US"
    assert "USE" in words
    prefix2, words2 = complete_at(FakeText("??? "))
    assert prefix2 == ""
    assert words2 == []


def test_ide_smoke():
    import pytest
    try:
        import tkinter as tk
        r = tk.Tk()
        r.destroy()
    except Exception:
        pytest.skip("nincs kijelzo")
    from hxbase.ide import HxIDE
    ide = HxIDE()
    try:
        ide.editor.insert("1.0", "IF m_x\n  ? 1\nENDIF\n")
        assert "ENDIF" in ide.editor.get("1.0", "end")
        assert ide.gutter is not None
    finally:
        try:
            ide.root.destroy()
        except Exception:
            pass
