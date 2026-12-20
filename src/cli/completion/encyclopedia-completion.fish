# Encyclopedia of Compartmental ODE Models - Fish completion
# Save this file to ~/.config/fish/completions/encyclopedia.fish

complete -c encyclopedia -l db-path -d "Path to SQLite database file."
complete -c encyclopedia -l format -s f -d "Output format: human (default) or json."
complete -c encyclopedia -l verbose -s v -d "Increase verbosity."
complete -c encyclopedia -l quiet -s q -d "Suppress non-essential output."
complete -c encyclopedia -l config -d "Path to configuration file."
complete -c encyclopedia -l help-json -d "Output machine-readable command discovery as JSON."
complete -c encyclopedia -l help -d "Show help."
complete -c encyclopedia -l version -d "Show version."

complete -c encyclopedia -n '__fish_use_command add' -l json -d "JSON string containing model data (non-interactive mode)."
complete -c encyclopedia -n '__fish_use_command add' -l dry-run -d "Validate without persisting to database."
complete -c encyclopedia -n '__fish_use_command add' -l confirm-auto -d "Skip confirmation prompts."

complete -c encyclopedia -n '__fish_use_command list' -l name-contains -d "Filter models by name (partial match)."
complete -c encyclopedia -n '__fish_use_command list' -l parameter-contains -d "Filter models by parameter name (partial match)."
complete -c encyclopedia -n '__fish_use_command list' -l compartment-contains -d "Filter models by compartment name (partial match)."
complete -c encyclopedia -n '__fish_use_command list' -l situation-contains -d "Filter models by situation name (partial match)."
complete -c encyclopedia -n '__fish_use_command list' -l article-contains -d "Filter models by article name (partial match)."
complete -c encyclopedia -n '__fish_use_command list' -l all-linear -d "Only show models with all linear parameters."
complete -c encyclopedia -n '__fish_use_command list' -l page -d "Page number for pagination (default: 1)."
complete -c encyclopedia -n '__fish_use_command list' -l limit -d "Maximum results per page (default: 50)."

complete -c encyclopedia -n '__fish_use_command view' -a 'name' -d "Name of the model to view."

complete -c encyclopedia -n '__fish_use_command delete' -a 'name' -d "Name of the model to delete."
complete -c encyclopedia -n '__fish_use_command delete' -l confirm-auto -d "Skip confirmation prompt."
complete -c encyclopedia -n '__fish_use_command delete' -l dry-run -d "Validate without persisting to database."

complete -c encyclopedia -n '__fish_use_command search' -l name-contains -d "Filter models by name (partial match)."
complete -c encyclopedia -n '__fish_use_command search' -l parameter-contains -d "Filter models by parameter name (partial match)."
complete -c encyclopedia -n '__fish_use_command search' -l compartment-contains -d "Filter models by compartment name (partial match)."
complete -c encyclopedia -n '__fish_use_command search' -l situation-contains -d "Filter models by situation name (partial match)."
complete -c encyclopedia -n '__fish_use_command search' -l article-contains -d "Filter models by article name (partial match)."
complete -c encyclopedia -n '__fish_use_command search' -l all-linear -d "Only show models with all linear parameters."

complete -c encyclopedia -n '__fish_use_command import' -a 'input_path' -d "Path to JSON import file."
complete -c encyclopedia -n '__fish_use_command import' -l dry-run -d "Validate without persisting to database."

complete -c encyclopedia -n '__fish_use_command export' -l output -s o -d "Output file path."
