# ==== arfix optional helpers ====
# These functions do not override standard shell commands.

arfix_cat() {
    command cat "$@" | arfix
}

arfix_grep() {
    command grep "$@" | arfix
}

arfix_head() {
    command head "$@" | arfix
}

arfix_tail() {
    command tail "$@" | arfix
}

# ==== end arfix optional helpers ====
