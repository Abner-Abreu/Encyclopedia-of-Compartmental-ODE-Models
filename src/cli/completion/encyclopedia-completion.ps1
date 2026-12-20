# Encyclopedia of Compartmental ODE Models - PowerShell completion
# To load this completion, add to your PowerShell profile ($PROFILE):
#   . /path/to/encyclopedia-completion.ps1

Register-ArgumentCompleter -Native -CommandName 'encyclopedia' -ScriptBlock {
    param($WordToComplete, $CommandAst, $CursorPosition)

    $commands = @('add', 'list', 'view', 'delete', 'search', 'import', 'export')
    $globalFlags = @(
        '--db-path', '--format', '-f', '--verbose', '-v',
        '--quiet', '-q', '--config', '--help-json', '--help', '--version'
    )

    $words = $CommandAst.CommandElements

    # If completing the first argument after the command name, suggest commands
    if ($words.Count -le 2) {
        $commands | Where-Object { $_ -like "$WordToComplete*" } | ForEach-Object {
            [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)
        }
        return
    }

    # Determine the subcommand
    $subcommand = $words[1]

    # Global flags (available everywhere)
    $globalFlags | Where-Object { $_ -like "$WordToComplete*" } | ForEach-Object {
        [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterName', $_)
    }

    # Subcommand-specific flags
    switch ($subcommand) {
        'add' {
            @('--json', '--dry-run', '--confirm-auto') | Where-Object { $_ -like "$WordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterName', $_)
            }
        }
        'list' {
            @('--name-contains', '--parameter-contains', '--compartment-contains',
              '--situation-contains', '--article-contains', '--all-linear',
              '--page', '--limit') | Where-Object { $_ -like "$WordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterName', $_)
            }
        }
        'delete' {
            @('--confirm-auto', '--dry-run') | Where-Object { $_ -like "$WordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterName', $_)
            }
        }
        'search' {
            @('--name-contains', '--parameter-contains', '--compartment-contains',
              '--situation-contains', '--article-contains', '--all-linear') | Where-Object { $_ -like "$WordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterName', $_)
            }
        }
        'import' {
            @('--dry-run') | Where-Object { $_ -like "$WordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterName', $_)
            }
        }
        'export' {
            @('--output', '-o') | Where-Object { $_ -like "$WordToComplete*" } | ForEach-Object {
                [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterName', $_)
            }
        }
    }
}
