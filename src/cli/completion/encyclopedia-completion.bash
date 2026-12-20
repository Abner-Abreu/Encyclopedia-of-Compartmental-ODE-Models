# Encyclopedia of Compartmental ODE Models - Bash completion
# Source this file in your .bashrc or .bash_profile:
#   source /path/to/encyclopedia-completion.bash

_encyclopedia_completion() {
    local cur prev opts
    COMPREPLY=()
    cur="${COMP_WORDS[COMP_CWORD]}"
    prev="${COMP_WORDS[COMP_CWORD-1]}"

    # Global flags
    local global_flags="--db-path --format -f --verbose -v --quiet -q --config --help --version --help-json"

    # Commands
    local commands="add list view delete search import export"

    if [[ ${cur} == -* ]] ; then
        COMPREPLY=( $(compgen -W "${global_flags}" -- ${cur}) )
    else
        COMPREPLY=( $(compgen -W "${commands}" -- ${cur}) )
    fi

    return 0
}

complete -o default -o nospace -F _encyclopedia_completion encyclopedia
complete -o default -o nospace -F _encyclopedia_completion python
