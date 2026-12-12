#!/bin/bash
# SPDX-FileCopyrightText: 2026 Andrii L <lebeden@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later
set -Eeuo pipefail
export LC_ALL=C
usage() { echo 'Usage: sudo ./install.sh [--uninstall | --help]'; }
fail() { echo "HoloNight: $*" >&2; exit 1; }
mode=install
case "${1:-}" in
    '') [[ $# == 0 ]] || { usage >&2; exit 2; } ;;
    --help) [[ $# == 1 ]] || exit 2; usage; exit 0 ;;
    --uninstall) [[ $# == 1 ]] || exit 2; mode=uninstall ;;
    *) usage >&2; exit 2 ;;
esac
[[ $EUID == 0 ]] || fail 'Root privileges are required.'
# Fixed system paths: tests rewrite these constants in an isolated script copy.
grub=/boot/grub
config=/etc/default/grub
dropins=/etc/default/grub.d
dest=$grub/themes/holonight
marker=.holonight-owned
begin='# BEGIN HOLONIGHT MANAGED'
end='# END HOLONIGHT MANAGED'
for tool in cp mv rm mkdir mktemp chmod chown find awk bash cat grep sed dirname; do
    command -v "$tool" >/dev/null || fail "Missing dependency: $tool"
done
[[ -d $grub && ! -L $grub && -f $grub/grub.cfg && ! -L $grub/grub.cfg && -f $config && ! -L $config ]] || fail 'Expected standard /boot/grub and /etc/default/grub layout.'
[[ ! -L $grub/themes && ! -L $dest ]] || fail 'Refusing a symlink installation destination.'
if [[ -e $dest ]]; then
    [[ -d $dest && -f $dest/$marker && ! -L $dest/$marker && $(cat "$dest/$marker") == holonight-grub-v1 ]] || fail 'Existing theme directory is not HoloNight-owned.'
    [[ -z $(find "$dest" -type l -print -quit) ]] || fail 'Installed theme contains symlinks; remove them before proceeding.'
fi
files=("$config")
if [[ -e $dropins || -L $dropins ]]; then
    [[ -d $dropins && ! -L $dropins ]] || fail 'Symlink configuration directory is unsupported.'
    for file in "$dropins"/*.cfg; do
        [[ -e $file || -L $file ]] || continue
        [[ -f $file && ! -L $file ]] || fail 'Unsupported configuration drop-in.'
        files+=("$file")
    done
fi
if [[ $mode == uninstall && ! -d $dest ]]; then
    if grep -Fx -- "$begin" "${files[@]}" >/dev/null; then
        : # The configuration still needs cleanup.
    elif [[ $? == 1 ]]; then
        echo 'HoloNight: no managed theme to uninstall.'
        exit 0
    else
        fail 'Could not read GRUB configuration.'
    fi
fi
if command -v update-grub >/dev/null; then
    generator=(update-grub)
elif command -v grub-mkconfig >/dev/null; then
    generator=(grub-mkconfig -o "$grub/grub.cfg")
else
    fail 'Missing update-grub or grub-mkconfig.'
fi
source_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/theme
if [[ $mode == install ]]; then
    [[ -f $source_dir/theme.txt && -s $source_dir/inter-24.pf2 && -s $source_dir/inter-20.pf2 && -d $source_dir/icons && -d $source_dir/licenses ]] || fail 'Incomplete adjacent theme/.'
    [[ -z $(find "$source_dir" -type l -print -quit) ]] || fail 'Packaged theme contains symlinks.'
    # Every quoted PNG/PF2 resource in the native theme must be present.
    while IFS= read -r resource; do
        [[ $resource != /* && $resource != *..* ]] || fail 'Unsafe theme resource.'
        if [[ $resource == *\** ]]; then
            for slice in c n ne e se s sw w nw; do
                resolved=${resource/\*/$slice}
                [[ -s $source_dir/$resolved ]] || fail "Missing resource: $resolved"
            done
        else
            [[ -s $source_dir/$resource ]] || fail "Missing resource: $resource"
        fi
    done < <(grep -oE '"[^"]*\.(png|pf2)"' "$source_dir/theme.txt" | sed 's/^"//; s/"$//')
fi
# Keep transaction files on the same filesystem as the destination.
transaction=$(mktemp -d "$grub/.holonight-transaction.XXXXXX")
committed=0
had_dest=0
rollback() {
    status=$?
    trap - EXIT INT TERM
    if (( committed )); then
        set +e
        restore_failed=0
        echo 'HoloNight: operation failed; restoring previous files.' >&2
        for i in "${!files[@]}"; do cp -a -- "$transaction/original-$i" "${files[$i]}" || restore_failed=1; done
        cp -a -- "$transaction/grub.cfg" "$grub/grub.cfg" || restore_failed=1
        rm -rf -- "$dest" || restore_failed=1
        if (( had_dest )); then cp -a -- "$transaction/previous" "$dest" || restore_failed=1; fi
        if (( restore_failed )); then
            echo "HoloNight: restoration incomplete; backups retained at $transaction" >&2
            exit 1
        fi
    elif (( status != 0 )); then
        echo 'HoloNight: operation failed before committing changes.' >&2
    fi
    rm -rf -- "$transaction"
    exit "$status"
}
trap rollback EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
cp -a -- "$grub/grub.cfg" "$transaction/grub.cfg"
if [[ -d $dest ]]; then had_dest=1; cp -a -- "$dest" "$transaction/previous"; fi
for i in "${!files[@]}"; do
    cp -a -- "${files[$i]}" "$transaction/original-$i"
    awk -v begin="$begin" -v end="$end" '
        $0 == begin {if (block) exit 2; block=1; next}
        $0 == end {if (!block) exit 2; block=0; next}
        !block {if ($0 ~ /^[[:space:]]*(export[[:space:]]+)?GRUB_THEME[[:space:]]*=/) print "# Disabled by HoloNight: " $0; else print}
        END {if (block) exit 2}
    ' "${files[$i]}" > "$transaction/new-$i"
    bash -n "$transaction/new-$i"
done
if [[ $mode == install ]]; then
    echo >> "$transaction/new-0"
    cat >> "$transaction/new-0" <<'CONFIG'
# BEGIN HOLONIGHT MANAGED
GRUB_THEME="/boot/grub/themes/holonight/theme.txt"
GRUB_FONT="/boot/grub/themes/holonight/inter-20.pf2"
GRUB_TERMINAL_OUTPUT="gfxterm"
# END HOLONIGHT MANAGED
CONFIG
    # Evaluate in GRUB's source order, without inherited GRUB settings.
    staged=()
    for i in "${!files[@]}"; do staged+=("$transaction/new-$i"); done
    bash --noprofile --norc -c '
        unset GRUB_THEME GRUB_FONT GRUB_TERMINAL GRUB_TERMINAL_OUTPUT
        for file; do source "$file"; done
        [[ $GRUB_THEME == /boot/grub/themes/holonight/theme.txt && $GRUB_FONT == /boot/grub/themes/holonight/inter-20.pf2 && $GRUB_TERMINAL_OUTPUT == gfxterm && ${GRUB_TERMINAL:-gfxterm} == gfxterm ]]
    ' bash "${staged[@]}" || fail 'Conflicting GRUB configuration overrides.'
    mkdir "$transaction/theme"
    if (( had_dest )) && [[ -d $dest/icons ]]; then cp -a -- "$dest/icons" "$transaction/theme/icons"; fi
    cp -a --no-preserve=ownership -- "$source_dir/." "$transaction/theme/"
    echo holonight-grub-v1 > "$transaction/theme/$marker"
    chown -R 0:0 "$transaction/theme"
    find "$transaction/theme" -type d -exec chmod 755 {} +
    find "$transaction/theme" -type f -exec chmod 644 {} +
else
    staged=()
    for i in "${!files[@]}"; do staged+=("$transaction/new-$i"); done
    bash --noprofile --norc -c '
        unset GRUB_THEME
        for file; do source "$file"; done
        [[ -z ${GRUB_THEME:-} ]]
    ' bash "${staged[@]}" || fail 'Configuration still selects a theme indirectly.'
fi
committed=1
for i in "${!files[@]}"; do cat "$transaction/new-$i" > "${files[$i]}"; done
mkdir -p -- "$grub/themes"
rm -rf -- "$dest"
if [[ $mode == install ]]; then mv -- "$transaction/theme" "$dest"; fi
"${generator[@]}"
committed=0
echo "HoloNight: $mode complete."
