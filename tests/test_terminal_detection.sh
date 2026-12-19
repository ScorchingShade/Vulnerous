#!/usr/bin/env bash
# Tests for the desktop/distribution aware terminal detection in killer.sh.
#
# Each scenario builds an isolated fake $PATH containing stub terminals
# that record how they were invoked, then sources killer.sh with that
# $PATH. This proves, for example, that a KDE Plasma session (Kali KDE)
# launches konsole instead of assuming gnome-terminal.
#
# Run from the repository root: ./tests/test_terminal_detection.sh

set -u

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
KILLER="$REPO_ROOT/killer.sh"
ORIGINAL_PATH="$PATH"
TMP_ROOT="$(mktemp -d)"
trap 'export PATH="$ORIGINAL_PATH"; rm -rf "$TMP_ROOT"' EXIT

PASS_COUNT=0
FAIL_COUNT=0
BIN=""
FAKE_TERMINAL_LOG=""

pass() {
	PASS_COUNT=$((PASS_COUNT + 1))
	printf 'ok - %s\n' "$1"
}

fail() {
	FAIL_COUNT=$((FAIL_COUNT + 1))
	printf 'FAIL - %s: %s\n' "$1" "$2"
}

assert_eq() {
	if [[ "$2" == "$3" ]]; then
		pass "$1"
	else
		fail "$1" "expected [$2] got [$3]"
	fi
}

assert_contains() {
	case "$3" in
		*"$2"*) pass "$1" ;;
		*) fail "$1" "output [$3] does not contain [$2]" ;;
	esac
}

# Create a scenario bin directory with stubs for the commands killer.sh
# runs at source time (hostname, wget) plus symlinks to the few external
# tools its detection helpers use (cat, sed, head, tr). Keeping $PATH
# limited to this directory makes detection independent of whatever
# terminals happen to be installed on the host running the tests.
begin_scenario() {
	export PATH="$ORIGINAL_PATH"
	BIN="$TMP_ROOT/$1"
	mkdir -p "$BIN"
	FAKE_TERMINAL_LOG="$TMP_ROOT/$1.log"
	: > "$FAKE_TERMINAL_LOG"
	export FAKE_TERMINAL_LOG

	printf '#!/bin/sh\necho 127.0.0.1\n' > "$BIN/hostname"
	printf '#!/bin/sh\necho 127.0.0.1\n' > "$BIN/wget"
	printf '#!/bin/sh\ncat\n' > "$BIN/awk"
	printf '#!/bin/sh\nexit 0\n' > "$BIN/tput"
	chmod +x "$BIN/hostname" "$BIN/wget" "$BIN/awk" "$BIN/tput"

	local tool
	for tool in cat sed head tr; do
		ln -s "$(command -v "$tool")" "$BIN/$tool"
	done

	unset TERMINAL DESKTOP_SESSION XDG_CURRENT_DESKTOP || true
}

# Fake terminal: records "<name>:<args>" to $FAKE_TERMINAL_LOG.
make_fake_terminal() {
	printf '#!/bin/sh\nprintf "%%s:%%s\\n" "${0##*/}" "$*" >> "$FAKE_TERMINAL_LOG"\n' > "$BIN/$1"
	chmod +x "$BIN/$1"
}

# Source killer.sh using only the scenario bin directory as $PATH.
activate_scenario() {
	export PATH="$BIN"
	# shellcheck disable=SC1090
	source "$KILLER"
}

end_scenario() {
	export PATH="$ORIGINAL_PATH"
}

# --- KDE Plasma (for example Kali Linux with KDE) -------------------------
begin_scenario kde
make_fake_terminal konsole
make_fake_terminal gnome-terminal
DESKTOP_SESSION=plasma
activate_scenario
assert_eq "KDE Plasma session detects konsole" "konsole" "$(detect_terminal)"
launch_in_terminal python3 "$REPO_ROOT/Source.py"
assert_eq "KDE launches suite via konsole -e" \
	"konsole:-e python3 $REPO_ROOT/Source.py" "$(cat "$FAKE_TERMINAL_LOG")"
end_scenario

# --- GNOME ------------------------------------------------------------------
begin_scenario gnome
make_fake_terminal gnome-terminal
make_fake_terminal konsole
DESKTOP_SESSION=ubuntu
activate_scenario
assert_eq "GNOME session detects gnome-terminal" "gnome-terminal" "$(detect_terminal)"
launch_in_terminal python3 "$REPO_ROOT/Vulweb.py" example.com
assert_eq "GNOME launches suite via gnome-terminal --" \
	"gnome-terminal:-- python3 $REPO_ROOT/Vulweb.py example.com" "$(cat "$FAKE_TERMINAL_LOG")"
end_scenario

# --- XFCE via XDG_CURRENT_DESKTOP -------------------------------------------
begin_scenario xfce
make_fake_terminal xfce4-terminal
XDG_CURRENT_DESKTOP=XFCE
activate_scenario
assert_eq "XFCE session detects xfce4-terminal" "xfce4-terminal" "$(detect_terminal)"
launch_in_terminal python3 "$REPO_ROOT/Source.py"
assert_eq "XFCE launches suite via xfce4-terminal -e" \
	"xfce4-terminal:-e python3 $REPO_ROOT/Source.py" "$(cat "$FAKE_TERMINAL_LOG")"
end_scenario

# --- $TERMINAL override wins over the desktop -------------------------------
begin_scenario terminal_override
make_fake_terminal konsole
make_fake_terminal kitty
DESKTOP_SESSION=plasma
TERMINAL=kitty
activate_scenario
assert_eq "TERMINAL=kitty overrides KDE default" "kitty" "$(detect_terminal)"
end_scenario

# --- $TERMINAL as an absolute path ------------------------------------------
begin_scenario terminal_path
make_fake_terminal custom-term
TERMINAL="$BIN/custom-term"
activate_scenario
assert_eq "TERMINAL path is honoured" "$BIN/custom-term" "$(detect_terminal)"
launch_in_terminal python3 "$REPO_ROOT/Source.py"
assert_eq "custom TERMINAL launched with -e" \
	"custom-term:-e python3 $REPO_ROOT/Source.py" "$(cat "$FAKE_TERMINAL_LOG")"
end_scenario

# --- Invalid $TERMINAL falls back to desktop detection ----------------------
begin_scenario terminal_invalid
make_fake_terminal konsole
DESKTOP_SESSION=plasma
TERMINAL=does-not-exist-vulnerous-term
activate_scenario
assert_eq "invalid TERMINAL falls back to konsole on KDE" "konsole" "$(detect_terminal)"
end_scenario

# --- No desktop variables: probe whatever terminal exists -------------------
begin_scenario probe_fallback
make_fake_terminal xterm
activate_scenario
assert_eq "no desktop env probes installed terminal (xterm)" "xterm" "$(detect_terminal)"
end_scenario

# --- No terminal at all: run directly in the current terminal ---------------
begin_scenario no_terminal
printf '#!/bin/sh\nprintf "direct:%%s\\n" "$*"\n' > "$BIN/directcmd"
chmod +x "$BIN/directcmd"
activate_scenario
detected="$(detect_terminal || true)"
assert_eq "no terminal available detects nothing" "" "$detected"
assert_eq "no terminal runs command directly" \
	"direct:hello world" "$(launch_in_terminal directcmd hello world)"
end_scenario

# --- Distribution check: pacman hint on Arch-like systems -------------------
begin_scenario pacman_hint
printf '#!/bin/sh\nexit 0\n' > "$BIN/pacman"
chmod +x "$BIN/pacman"
activate_scenario
assert_eq "pacman detected as package manager" "pacman" "$(detect_package_manager)"
distro="$(detect_distro)"
if [[ -n "$distro" ]]; then
	pass "distribution detected ($distro)"
else
	fail "distribution detected" "detect_distro returned empty output"
fi
hint_output="$(check_prerequisites)"
assert_contains "missing tools hint uses pacman on Arch-like systems" \
	"sudo pacman -S nmap bc" "$hint_output"
end_scenario

printf '\n%d passed, %d failed\n' "$PASS_COUNT" "$FAIL_COUNT"
[[ "$FAIL_COUNT" -eq 0 ]]
