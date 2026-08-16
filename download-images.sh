#!/usr/bin/env bash
# Downloads the original VIPACH images (hosted on Wix's CDN) into ./images.
# Run this once locally after cloning the repo — the AI sandbox that generated
# this site had no outbound network access to static.wixstatic.com, so the
# HTML currently references these filenames but the images folder is empty
# until you run this script.
#
# Usage: bash download-images.sh

set -e
cd "$(dirname "$0")/images"

fetch () {
  local out="$1"
  local url="$2"
  echo "-> $out"
  curl -sL -A "Mozilla/5.0" "$url" -o "$out"
}

fetch "logo.png"              "https://static.wixstatic.com/media/b0aee1_a9bd75113a5f4b6f83e9277795cec481~mv2.png"
fetch "logo-alt.png"          "https://static.wixstatic.com/media/b0aee1_9c13ad951ca541c586c7126e570279f9~mv2.png"

fetch "hero-home.jpg"         "https://static.wixstatic.com/media/b0aee1_75e83c8e82ba47e59d471ea7c22b7569~mv2.jpg"

# Generic subpage header background (used across all inner pages, same as
# the original Wix site's "Abstract Blue Gradient" banner image)
for name in hero-about hero-exhibitions hero-media hero-photostudio hero-events hero-photography hero-gallery hero-teambuilding hero-contact; do
  fetch "${name}.jpg"         "https://static.wixstatic.com/media/11062b_b9e4eaeea1e14361a9922299ada08703~mv2.jpg"
done

fetch "exhibit-eletemkepe.jpg"   "https://static.wixstatic.com/media/b0aee1_506e478e39ce41f8ac77ae5ed4230ae8~mv2.jpg"
fetch "exhibit-asilikeit.jpg"    "https://static.wixstatic.com/media/b0aee1_d27a29eada734b63b5d9aa841e40b3cb~mv2.jpg"
fetch "exhibit-femmefatale.jpg"  "https://static.wixstatic.com/media/b0aee1_fc0b51b5f0dc4ad9ba02785286d8e7e2~mv2.jpg"
fetch "exhibit-en-a-no.jpg"      "https://static.wixstatic.com/media/b0aee1_69ff1c41836d48bf975c3fec04d555bb~mv2.jpg"
fetch "exhibit-touch.jpg"        "https://static.wixstatic.com/media/b0aee1_70a78a6dc75a4c6aa1d7ee3a43b20c41~mv2.jpg"

echo "Done. All images saved into ./images"
