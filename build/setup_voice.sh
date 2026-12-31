#!/usr/bin/env bash
# English narrator for Reels (owner decision 22 Nov 2026): Kokoro v1.0, voice af_heart (Apache-2.0, offline),
# run with the sherpa-onnx command-line binaries. Downloads ~470 MB from GitHub releases once per session.
#   bash build/setup_voice.sh && source ~/voice-tools/env.sh
# The narrator speaks ENGLISH ONLY. Italian is always the owner's own recording (build/voice.py enforces it).
set -euo pipefail
T="${VOICE_TOOLS:-$HOME/voice-tools}"
mkdir -p "$T" && cd "$T"
R=https://github.com/k2-fsa/sherpa-onnx/releases/download
get() { [ -d "$2" ] || { echo "downloading $2"; curl -sSL --max-time 900 "$R/$1/$2.tar.bz2" | tar xj; }; }
get v2.0.1 sherpa-onnx-v2.0.1-linux-x64-shared
get tts-models kokoro-multi-lang-v1_0
cat > env.sh <<ENV
export KOKORO_DIR=$T/kokoro-multi-lang-v1_0
export SHERPA_DIR=$T/sherpa-onnx-v2.0.1-linux-x64-shared
ENV
# The band for Fox stories (build/story/band.py): fluidsynth and the MIT-licensed FluidR3 sound bank, about 150 MB. Without it the film gets plainer music.
command -v fluidsynth >/dev/null && [ -f /usr/share/sounds/sf2/FluidR3_GM.sf2 ] || {
  S=$(command -v sudo || true)
  { $S apt-get install -y --no-install-recommends fluidsynth fluid-soundfont-gm || { $S apt-get update -q && $S apt-get install -y --no-install-recommends fluidsynth fluid-soundfont-gm; }; } >/dev/null 2>&1 \
    || echo "WARNING: fluidsynth could not be installed"
}
echo "ready: source $T/env.sh"
