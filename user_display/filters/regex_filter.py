import re

def regex(field, pattern, flags=0):
    compiled = re.compile(pattern, flags)
    def f(u):
        return bool(compiled.search(str(u.get(field, ""))))
    return f
