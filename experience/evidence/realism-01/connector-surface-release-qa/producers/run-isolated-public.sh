set -eu
release_root=/workspace/TourGuideAI
release_workspace="$release_root/artifacts/realism-01/surface-release/qa"
release_temporary="$release_root/artifacts/surface-release-qa-tmp"
release_node=$(command -v node)
exec bwrap --unshare-user --uid 0 --gid 0 --unshare-pid --die-with-parent --new-session \
  --ro-bind / / --proc /proc --dev /dev \
  --bind "$release_workspace" "$release_workspace" \
  --bind "$release_temporary" "$release_temporary" \
  --bind "$release_workspace/nssdb" /home/agent/.pki/nssdb \
  --chdir "$release_root" \
  "$release_node" "$@"
