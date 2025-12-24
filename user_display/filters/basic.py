def name_contains(term, case_sensitive=False):
    term_cmp = term if case_sensitive else term.lower()
    def f(u):
        name = u.get("name", "")
        name_cmp = name if case_sensitive else name.lower()
        return term_cmp in name_cmp
    return f


def email_contains(term):
    def f(u):
        return term in u.get("email", "")
    return f


def role_is(role):
    def f(u):
        return u.get("role") == role
    return f


def status_is(status):
    def f(u):
        return u.get("status") == status
    return f
