# Desktop launches can omit Homebrew from PATH. Keep explicit tool choices first.
for brew_bin in /opt/homebrew/bin /usr/local/bin; do
    if [ -x "$brew_bin/brew" ]; then
        case ":$PATH:" in
            *":$brew_bin:"*) ;;
            *) PATH="$PATH:$brew_bin" ;;
        esac
    fi
done
export PATH
