"""Answer marking: text match after normalising formatting (spaces in numbers, LaTeX, unicode subscripts)."""
import re, unicodedata


def clean(s):
    s = unicodedata.normalize("NFKC", str(s)).lower()          # H₂O -> h2o, narrow spaces -> space
    s = re.sub(r"\\d?frac\{(\d+)\}\{(\d+)\}", r"\1/\2", s)      # \frac{1}{8} -> 1/8
    s = s.replace("{,}", "")                                    # 2{,}001 -> 2001
    s = re.sub(r"(?<=\d) (?=\d{3}\b)", "", s)                   # 4 410 -> 4410
    return re.sub(r"[,*$\\]", "", s).strip()


def correct(answer, expected):
    """expected may list alternatives separated by |; any one appearing as a whole token counts."""
    ans = clean(answer)
    alts = [clean(a) for a in str(expected).split("|") if clean(a)]
    return any(re.search(rf"(?<!\w){re.escape(a)}(?!\w)", ans) for a in alts)