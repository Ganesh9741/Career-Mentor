import re

REPLACEMENTS = [
    ("c#", " csharp "), ("c++", " cpp "), ("vb.net", " vbnet "), (".net", " dotnet "),
    ("node.js", " nodejs "), ("react.js", " react "), ("reactjs", " react "),
    ("vue.js", " vue "), ("scikit-learn", " scikit learn "), ("sklearn", " scikit learn "),
    ("ci/cd", " ci cd "), ("html5", " html "), ("css3", " css "),
    ("microsoft excel", " excel "), ("ms excel", " excel "),
    ("microsoft sql server", " sql "), ("ms sql", " sql "),
]


def normalize(text):
    text = text.lower()
    for old, new in REPLACEMENTS:
        text = text.replace(old, new)
    return re.sub(r"[^a-z0-9\s]", " ", text)
