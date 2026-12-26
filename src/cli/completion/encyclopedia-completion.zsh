# Encyclopedia of Compartmental ODE Models - Zsh completion
# Source this file in your .zshrc:
#   source /path/to/encyclopedia-completion.zsh

#compdef encyclopedia

_encyclopedia() {
    local -a commands global_flags
    commands=(
        'add:Add a new model'
        'list:List models with optional filters'
        'view:View full model details'
        'delete:Delete a model'
        'search:Search models by name/param/compartment/article'
        'import:Import models from JSON file'
        'export:Export models to JSON file'
    )
    global_flags=(
        '--db-path:Path to SQLite database file'
        '--format -f:Output format: human (default) or json'
        '--verbose -v:Increase verbosity'
        '--quiet -q:Suppress non-essential output'
        '--config:Path to configuration file'
        '--help-json:Output machine-readable command discovery as JSON'
        '--help:Show help'
        '--version:Show version'
    )

    if (( CURRENT == 2 )); then
        _describe 'command' commands
    elif [[ ${words[CURRENT]} == -* ]]; then
        _describe 'option' global_flags
    fi
}

_encyclopedia "$@"
