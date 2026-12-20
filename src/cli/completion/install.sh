#!/usr/bin/env bash
#
# Encyclopedia of Compartmental ODE Models - Shell completion installer
#
# Detects the current shell and sources (or copies) the appropriate completion
# file so that `encyclopedia` commands and flags are tab-completable.
#
# Usage (one-liner):
#   curl -fsSL <URL_TO_THIS_FILE> | bash
#   ./src/cli/completion/install.sh
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
COMPLETION_DIR="${REPO_ROOT}/src/cli/completion"

detect_shell() {
    case "${SHELL:-}" in
        */bash) echo "bash" ;;
        */zsh)  echo "zsh"  ;;
        */fish) echo "fish" ;;
        */pwsh*|*/powershell*) echo "powershell" ;;
        *)
            # Fallback: inspect the parent process name
            local parent
            parent="$(ps -p "$PPID" -o comm= 2>/dev/null || true)"
            case "${parent}" in
                *bash*) echo "bash" ;;
                *zsh*)  echo "zsh"  ;;
                *fish*) echo "fish" ;;
                *pwsh*|*powershell*) echo "powershell" ;;
                *) echo "unknown" ;;
            esac
            ;;
    esac
}

install_bash() {
    local target="${HOME}/.bashrc"
    local line="source ${COMPLETION_DIR}/encyclopedia-completion.bash"
    if grep -q "encyclopedia-completion.bash" "${target}" 2>/dev/null; then
        echo "Bash completion already configured in ${target}"
    else
        echo "" >> "${target}"
        echo "# Encyclopedia CLI completion" >> "${target}"
        echo "${line}" >> "${target}"
        echo "Bash completion installed in ${target}. Run: source ${target}"
    fi
}

install_zsh() {
    local target="${HOME}/.zshrc"
    local line="source ${COMPLETION_DIR}/encyclopedia-completion.zsh"
    if grep -q "encyclopedia-completion.zsh" "${target}" 2>/dev/null; then
        echo "Zsh completion already configured in ${target}"
    else
        echo "" >> "${target}"
        echo "# Encyclopedia CLI completion" >> "${target}"
        echo "${line}" >> "${target}"
        echo "Zsh completion installed in ${target}. Run: source ${target}"
    fi
}

install_fish() {
    local target_dir="${HOME}/.config/fish/completions"
    local target="${target_dir}/encyclopedia.fish"
    mkdir -p "${target_dir}"
    cp "${COMPLETION_DIR}/encyclopedia-completion.fish" "${target}"
    echo "Fish completion installed in ${target}. Restart fish or run: source ${target}"
}

install_powershell() {
    local target
    target="$(powershell -NoProfile -Command 'Write-Output $PROFILE' 2>/dev/null || echo "")"
    if [[ -z "${target}" ]]; then
        echo "Could not determine PowerShell profile path."
        echo "Manually dot-source: . ${COMPLETION_DIR}/encyclopedia-completion.ps1"
        return
    fi
    local line=". ${COMPLETION_DIR}/encyclopedia-completion.ps1"
    if grep -q "encyclopedia-completion.ps1" "${target}" 2>/dev/null; then
        echo "PowerShell completion already configured in ${target}"
    else
        echo "" >> "${target}"
        echo "# Encyclopedia CLI completion" >> "${target}"
        echo "${line}" >> "${target}"
        echo "PowerShell completion installed in ${target}. Run: . ${target}"
    fi
}

main() {
    local shell
    shell="$(detect_shell)"
    echo "Detected shell: ${shell}"

    case "${shell}" in
        bash)  install_bash  ;;
        zsh)   install_zsh   ;;
        fish)  install_fish  ;;
        powershell) install_powershell ;;
        unknown)
            echo "Could not detect shell. Completion files are in:"
            echo "  ${COMPLETION_DIR}/"
            echo "Manually source the appropriate file for your shell."
            ;;
    esac
}

main "$@"
